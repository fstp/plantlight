# ESPHome + Home Assistant deployment

The plant light is driven by an **ESP32-C3 SuperMini** on **GPIO4**, replacing the stock
controller IC's pin 12 command. The ESPHome config is `esphome/plant-light.yaml`; it defines a
monochromatic Home Assistant light (`light.plant_light`) at the stock 24.87 kHz LEDC
frequency with gamma 2.2 and a 1 s default fade.

## What the config does

- `output: ledc` on GPIO4 at `24870Hz` (the measured stock command).
- `light: monochromatic` with `gamma_correct: 2.2`, `default_transition_length: 1s`.
- `restore_mode: ALWAYS_OFF`: the light is off at cold boot / after a power cut and is never
  restored on. Home Assistant turns it on. The 10 kΩ pull-down on the command node keeps it
  off while the C3 is resetting.
- `api:` with an encryption key (`api_encryption_key`) for Home Assistant, `ota:` with a
  password (`ota_password`), `wifi:` using the existing `wifi_ssid` / `wifi_password`
  secrets, and a password-protected fallback AP `plant-light-fallback`
  (`plant_light_ap_password`) if Wi-Fi is unavailable.
- A Wi-Fi signal diagnostic sensor and a restart button are exposed as diagnostics.

`secrets.yaml` (never committed) must define `wifi_ssid`, `wifi_password`,
`api_encryption_key`, `ota_password` and `plant_light_ap_password`.

## OLED status display

The SuperMini OLED module has a 0.42" 72×40 SSD1306 panel wired **inside the module** to
SDA = GPIO5, SCL = GPIO6 (address 0x3C) — not the C3's default I2C pins, and those GPIOs are
not on the rev-6 carrier headers (J3/J4 leave them unconnected). `plant-light.yaml` defines an
`i2c` bus on GPIO5/6, a Roboto 9 px font and an `ssd1306_i2c` display (model "SSD1306 72x40",
`update_interval: 2s`) that shows three lines:

- `WiFi OK` / `WiFi --` — `wifi::global_wifi_component->is_connected()`
- `Dim  nn%` — effective HA brightness (`state × brightness`, the slider value, live while fading)
- `PWM  nn%` — the actual LEDC duty after the 2.2 gamma (`level^2.2`)

The text orientation assumes the module sits with its USB-C end toward the carrier top edge
(the enclosure's USB slot); if the screen reads upside down, set `rotation: 180` on the display.
The carrier enclosure lid has a 13 × 10 mm window over the panel (see `enclosure/README.md`).
The font is pulled at compile time with `gfonts://Roboto@Medium`; to build offline, put a
`.ttf` next to the YAML and change `file:` to it.

## Deploying

Copy `plant-light.yaml` into your ESPHome config directory next to a `secrets.yaml` that
defines `wifi_ssid`, `wifi_password`, `api_encryption_key`, `ota_password` and
`plant_light_ap_password`.

Validate and compile:

```bash
esphome config plant-light.yaml
esphome compile plant-light.yaml
```

The compiled images land under `.esphome/build/plant-light/build/` in the ESPHome config
directory (`firmware.factory.bin` for the first USB flash, `firmware.ota.bin` for OTA). **The
images embed the Wi-Fi and API credentials from `secrets.yaml`; do not share or commit the
`.bin` files.** Only `plant-light.yaml` belongs in git.

### First flash (USB-C)

1. Connect the C3 SuperMini to the computer with a USB-C **data** cable.
2. Open the ESPHome dashboard, select **Plant Light**, and use **Install** (the browser
   WebSerial path), or download `firmware.factory.bin` from the server and flash it with
   esptool at address `0x0`. If the board does not enter download mode, hold **BOOT**, tap
   **RESET**, then release **BOOT**.
3. After flashing, reset the board. It joins the Wi-Fi in `secrets.yaml` and advertises
   `plant-light.local` over mDNS.

### Add to Home Assistant

Once the board is on the network, Home Assistant should discover it under
**Settings → Devices & services → ESPHome** (the device name is `plant-light`, host
`plant-light.local`, API port 6053). Add it, then you get `light.plant_light` plus the Wi-Fi
signal diagnostic and restart button. If discovery does not fire, choose **Add integration →
ESPHome** and enter `plant-light.local` (or the device's IP) with port `6053`.

The HA brightness slider is perceptual because of `gamma_correct: 2.2`. To reproduce a stock
level's linear duty, set HA brightness to `duty^(1/2.2)`:

| Stock level | Pin 12 duty | HA brightness |
|---|---:|---:|
| L1 full | 100 % | 100 % |
| L2 | 79.6 % | 90 % |
| L3 | 59.7 % | 79 % |
| L4 | 39.8 % | 66 % |
| L5 min | 20.0 % | 48 % |

`light.turn_on` with a `transition` (or the 1 s default) fades smoothly; `light.turn_off`
fades down. Average LED current still follows the linear duty, not the HA slider value.

## Wiring reminder

Follow the phase-3 rules before connecting the light: isolate the stock IC from the pin 12
node, add the ~10 kΩ pull-down, check the node stays within 0–3.3 V before wiring, and never
feed the C3 from the HT7533 or connect its 5 V pin while USB-C is plugged in. Connect C3 GND
to control-board pin 11, GPIO4 to the isolated pin 12 node through any existing series
resistor, and power the C3 from USB during bring-up (later a proper 5 V buck from the 24 V
rail).

## If you prefer the Arduino bench firmware

`firmware/pwm_sweep/` remains the diagnostic PWM generator (serial `f`, `d`, `set`, `sweep`,
`level`, `status`); it is not needed for the HA deployment.
