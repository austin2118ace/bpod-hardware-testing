# bpod-hardware-testing

Hardware test fixture firmware and Python interface for automated testing of Bpod hardware (including via a GitHub runner).

## Overview

This repository provides two main components:

- **Microcontroller firmware** (`hardware/firmware/`): PlatformIO firmware targeting an Adafruit QT Py RP2040 wired to a Bpod state machine to read its outputs and drive/monitor its inputs.
- **Python wrapper** (`src/`): A Python interface to the test fixture hardware that verifies the success or failure of Bpod state machines by inspecting hardware inputs and outputs. It is intended to be used via a context manager within the `bpod-rig` unit test suite.

## Repository Structure

```text
bpod-hardware-testing/
├── docs/                         # Project documentation
├── hardware/
│   └── firmware/                 # PlatformIO project and QT Py RP2040 firmware
├── schema/                       # Shared communication/message schemas
├── src/
│   └── bpod_hardware_testing/    # Python wrapper package
└── tests/                        # Unit tests
```

## Python Setup

```bash
uv sync
uv run pytest
uv run ruff check
uv run pyright
```

## Firmware Setup (PlatformIO)

```bash
cd hardware/firmware
pio run
pio run -t upload
pio device monitor
pio test -e native
```

## License

MIT License. See [LICENSE](LICENSE) for details.
