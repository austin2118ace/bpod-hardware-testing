# TODO

## Testing & Validation
- [ ] Add unit tests validating per-revision hardware channel mappings (`2.5`, `2+`, and future revisions) against a ground-truth Bpod source (e.g., `sanworks/Bpod_StateMachine_Firmware` hardware descriptors, `sanworks/Bpod_Gen2`, Sanworks Bpod Wiki `fsm2.5`/`fsm2plus` specs, or `bpod-core`'s hardware descriptors).
- [ ] Add unit tests for `constants.py` and `protocol.py` (NDJSON serialization round-trips, validation errors, and a freshness check against `schema/protocol.schema.json`).

## Schema & Protocol
- [ ] Export `schema/protocol.schema.json` from `protocol.build_json_schema()`.
- [ ] Write `schema/protocol.md` with wire-format rules and example NDJSON transcripts.

## Python Interface (`src/`)
- [ ] Remove misplaced `src/__init__.py` (`git rm src/__init__.py`).
- [ ] Implement serial transport (`pyserial`), in-memory simulator backend, context-manager fixture client, and trace assertion helpers.

## Firmware (`hardware/firmware/`)
- [ ] Create portable `include/pin_map.h` with per-revision channel tables sharing physical GPIO pin constants.
- [ ] Create `include/hal.h`, `src/engine.cpp`, and `src/protocol.cpp` (`ArduinoJson` v7).
- [ ] Add host-side C++ unit tests runnable via `pio test -e native`.

## Hardware & Integration
- [ ] Document Adafruit QT Py RP2040 ↔ Bpod BNC wiring in `hardware/wiring.md` (10kΩ / 10kΩ voltage divider on Bpod `TTLOut` → QT Py inputs, direct 3.3V drive on QT Py outputs → Bpod `TTLIn`, common GND).
- [ ] Flash QT Py RP2040 and run a 4-channel BNC bench smoke test (open-loop and closed-loop).
- [ ] Add GitHub Actions workflows for Python checks and PlatformIO firmware builds/native tests, and integrate into `bpod-rig`.

## Post-v1
- [ ] Add Behavior Port breakout support (`Port*`, `Valve*`, `PWM*`).
- [ ] Add RS422 UART module testing support once adapter hardware arrives.
