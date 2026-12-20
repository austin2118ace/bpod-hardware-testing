# bpod-hardware-testing

Hardware test fixture firmware and Python interface for automated testing of Bpod hardware (including via a GitHub runner).

## Overview

This repository provides two main components:

- **Microcontroller firmware** (`hardware/firmware/`): PlatformIO firmware targeting an Adafruit QT Py RP2040 wired to a Bpod state machine to read its outputs and drive/monitor its inputs.
- **Python wrapper** (`src/`): A Python interface to the test fixture hardware that verifies the success or failure of Bpod state machines by inspecting hardware inputs and outputs. It is intended to be used via a context manager within the `bpod-rig` unit test suite.

## Design & Scope

- **Standalone GPIO fixture:** The fixture has **no** Bpod serial connection and **no** dependency on `bpod-core`. The test runner talks to the Bpod and the fixture independently over separate USB serial ports using newline-delimited JSON (NDJSON).
- **Static per-revision wiring map:** Firmware defines a user-editable static `pin_map.h` mapping logical channels to microcontroller GPIOs per Bpod hardware revision. At startup, `info` reports supported revisions and limits while `revision_info` inspects a revision's wired channels. Before a run, `configure` selects the Bpod `hardware_revision`, explicit `monitor` / `drive` channel lists (activating only the channels under test to prevent floating noise), and `persistent` behavior across `reset`.
- **Channel naming & direction convention:** The Bpod role uses `BpodDirection` (`input`/`output`), while the fixture's role uses `FixtureDirection` (`monitor`/`drive`):

  | Channel Example | Bpod Perspective (`BpodDirection`) | Fixture Perspective (`FixtureDirection`) | Fixture Role |
  | --- | --- | --- | --- |
  | `TTLOut1`, `TTLOut2` | `output` | `monitor` | Monitored & timestamped |
  | `TTLIn1`, `TTLIn2` | `input` | `drive` | Driven by time or edge triggers |

- **Timing, triggers & report:** `DriveEvent` items loaded via `load` explicitly specify either `latched=True` or a `duration_us` pulse, using open-loop (`time`) or closed-loop (`edge`) triggers. Under `first_edge` sync, timed triggers do not start counting until `t = 0` locks, and `pre_sync` selects whether earlier events are discarded (`"discard"`) or shifted relative to `first_edge` (`"offset"`). After `stop`, `read` returns a `report` with per-channel `ChannelTrace` records for both `monitored` and `driven` channels to support round-trip latency verification.
- **v1 scope:** Targets Bpod hardware revisions `2.5` and `2+` across 4 BNC channels (`TTLIn1`–`2`, `TTLOut1`–`2`), using portable Arduino firmware (starting on the Adafruit QT Py RP2040). Behavior Ports and RS422 UART module testing are deferred to later versions.
- **Typical session lifecycle:** `info` → `revision_info` → `configure` → `load` → `arm` → *(run FSM on Bpod)* → `stop` → `read` → `reset`.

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
