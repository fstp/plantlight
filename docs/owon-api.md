# Owon VDS1022I software on burken

Installed at `/home/fstp/github/OWON-VDS1022` — unofficial improved release of OWON's 1.1.1 app.

- **GUI**: Java (JRE 8+, 11+ recommended), `install-linux.sh`.
- **Python API**: `api/python/vds1022` → `pip install api/python` (user install is fine).
- The same hardware is sold as Multicomp Pro MP720016/MP720017 and PeakTech 1290.

## API surface

Taken from the README examples in that repo:

```python
from vds1022 import *

dev = VDS1022(debug=0)
dev.set_sampling('100k')                              # samples per second
dev.set_channel(CH1, range='10v', offset=1/10, probe='x10')
dev.set_channel(CH2, range='20v', coupling=DC, offset=5/10, probe='x10')
dev.set_trigger(CH1, EDGE, RISE, position=1/2, level='2v')

frames = dev.fetch()                                  # one acquisition
frames.ch1.rms()
frames.plot()                                         # Jupyter/notebook plotting

for frames in dev.fetch_iter(freq=2):                 # continuous acquisitions
    ...
```

## Why this matters here

`fetch()` hands back the samples in Python, so a capture can go straight to
`captures/YYYYMMDD-HHMM_<phase>_<node>_<level>_<ch>.csv` with the scope settings written into a
sidecar JSON — no GUI export step, and no chance of the index row drifting from the trace.

## Environment (uv)

`pyproject.toml` pins the API to the upstream commit; `uv.lock` pins the whole transitive set.

```bash
uv sync
uv run python -c "from vds1022 import VDS1022; print('ok')"
```

- uv is **asdf-managed** on burken: `~/.tool-versions` → `uv 0.11.7`, shim at `~/.asdf/shims/uv`.
  Non-interactive SSH sessions need
  `export PATH="$HOME/bin:$HOME/.asdf/shims:$HOME/.local/bin:$PATH"` — the shims are not on PATH
  otherwise, and the shim itself needs `~/bin` (where the `asdf` binary lives).
- The committed `uv.lock` is read by 0.11.7 (`uv sync --frozen` verified).
- The dependency is a **git URL with `#subdirectory=api/python`**, not a local path, so the lock
  resolves on the server mirror as well as on the bench.
- `.venv` is ~169 MB because the API pulls plotting deps (bokeh, pandas, pillow). It is gitignored;
  `uv.lock` is committed.
- Never hand-install into `.venv` — add to `pyproject.toml` and `uv sync`, otherwise the next sync
  drops the package.
- Analysis scripts stay stdlib-only, so they run under a plain `python3` without the env.

## To verify with the scope plugged in

1. `lsusb | grep -i owon` — if PyUSB cannot claim the device, it is a udev/permissions problem,
   not a code one.
2. Run the README example against CH1 with the probe on the calibration pin.

Note: the VDS1022**I** is the isolated variant — the USB side is galvanically separated, so the PC
is safe, but the two probe grounds are still common with each other.
