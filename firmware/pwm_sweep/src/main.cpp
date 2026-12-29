// Phase-3 bench PWM generator for the plant-light controller project.
//
// Replaces the stock controller IC's dimming output with a known, sweepable PWM
// signal, so the LED driver's response can be mapped and the stock behaviour
// reproduced. Works with Arduino-ESP32 core 2.x and 3.x.
//
// Serial @115200:
//   help            this text
//   f <hz>          set frequency (clamped 20..40000)
//   d <0..100>      set duty in percent
//   set <hz> <pct>  both at once
//   sweep           frequency x duty grid, 3 s per step (blocking)
//   level <n>       replay stock level n from kLevels (filled from FINDINGS.md)
//   status          print current settings
//   off             duty 0
//
// Every applied setting prints a machine-readable marker:
//   #STEP f=<hz> d=<pct>
// Put that line in the capture name, so a trace can never drift from its setting.

#include <Arduino.h>
#include <math.h>

#ifndef LED_PIN
#define LED_PIN 4      // ESP32-C3 SuperMini: GPIO4 (3.3 V logic)
#endif

static const uint8_t kResBits = 10;
static const uint32_t kMaxDuty = (1u << kResBits) - 1;
static const uint32_t kMinHz = 40;     // 10-bit on 40 MHz XTAL: ~39 Hz min
static const uint32_t kMaxHz = 39000;  // 10-bit on 40 MHz XTAL: 39.06 kHz max

static uint32_t gHz = 1000;
static float gDuty = 0.0f;

#if !(defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3)
static const uint8_t kChan = 0;
#endif

// Stock power levels, filled in from FINDINGS.md once phase 2 is measured.
struct Level {
  uint32_t hz;
  float duty;
};

static const Level kLevels[] = {
    // { 1000, 10.0f },
    // { 1000, 35.0f },
};
static const size_t kLevelCount = sizeof(kLevels) / sizeof(kLevels[0]);

static void pwmApply(uint32_t hz, float duty) {
  if (hz < kMinHz) hz = kMinHz;
  if (hz > kMaxHz) hz = kMaxHz;
  if (duty < 0.0f) duty = 0.0f;
  if (duty > 100.0f) duty = 100.0f;

  uint32_t counts = (uint32_t)lroundf(duty / 100.0f * (float)kMaxDuty);

#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  if (!ledcChangeFrequency(LED_PIN, hz, kResBits)) {
    Serial.println("#ERR ledcChangeFrequency failed");
    return;
  }
  ledcWrite(LED_PIN, counts);
#else
  if (ledcSetup(kChan, hz, kResBits) == 0) {
    Serial.println("#ERR ledcSetup failed");
    return;
  }
  ledcWrite(kChan, counts);
#endif

  gHz = hz;
  gDuty = duty;
  Serial.printf("#STEP f=%lu d=%.1f\n", (unsigned long)gHz, gDuty);
}

static void printStatus() {
  Serial.printf("#STATUS f=%lu d=%.1f pin=%d bits=%u\n",
                (unsigned long)gHz, gDuty, LED_PIN, (unsigned)kResBits);
}

static void sweep() {
  static const uint32_t freqs[] = {100, 200, 500, 1000, 2000, 5000, 10000, 20000};
  static const float duties[] = {5, 10, 20, 40, 60, 80, 95};

  Serial.println("#SWEEP start");
  for (uint32_t f : freqs) {
    for (float d : duties) {
      pwmApply(f, d);
      delay(3000);
    }
  }
  Serial.println("#SWEEP done");
  pwmApply(1000, 0.0f);
}

static void printHelp() {
  Serial.println("commands: help | f <hz> | d <pct> | set <hz> <pct> | sweep | level <n> | status | off");
}

void setup() {
  Serial.begin(115200);
  delay(200);

#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
  if (!ledcAttach(LED_PIN, gHz, kResBits)) {
    Serial.println("#ERR ledcAttach failed");
  }
#else
  ledcSetup(kChan, gHz, kResBits);
  ledcAttachPin(LED_PIN, kChan);
#endif

  Serial.println();
  Serial.println("# plant-light PWM sweep, phase 3");
  printHelp();
  pwmApply(gHz, gDuty);
}

void loop() {
  static String line;

  while (Serial.available()) {
    char c = (char)Serial.read();
    if (c == '\r') continue;
    if (c != '\n') {
      line += c;
      if (line.length() > 64) line = "";
      continue;
    }

    line.trim();
    if (line.length() == 0) continue;

    if (line == "help" || line == "h") {
      printHelp();
    } else if (line == "status") {
      printStatus();
    } else if (line == "off") {
      pwmApply(gHz, 0.0f);
    } else if (line == "sweep") {
      sweep();
    } else if (line.startsWith("f ")) {
      pwmApply((uint32_t)line.substring(2).toInt(), gDuty);
    } else if (line.startsWith("d ")) {
      pwmApply(gHz, line.substring(2).toFloat());
    } else if (line.startsWith("set ")) {
      int space = line.indexOf(' ', 4);
      uint32_t hz = (uint32_t)line.substring(4, space).toInt();
      float duty = line.substring(space + 1).toFloat();
      pwmApply(hz, duty);
    } else if (line.startsWith("level ")) {
      int n = line.substring(6).toInt();
      if (n < 1 || (size_t)n > kLevelCount) {
        Serial.printf("#ERR no level %d (table has %u entries)\n", n, (unsigned)kLevelCount);
      } else {
        pwmApply(kLevels[n - 1].hz, kLevels[n - 1].duty);
      }
    } else {
      Serial.printf("#ERR unknown: %s\n", line.c_str());
    }
    line = "";
  }
}
