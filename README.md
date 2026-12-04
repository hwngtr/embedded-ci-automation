# Embedded CI/CD Automation Toolkit

End-to-end embedded software integration pipeline using a simulated sensor-node firmware, Python build/flash automation, integration tests with JUnit XML reporting, and Jenkins / GitHub Actions CI.

## Why This Exists

In embedded software teams, manual builds and device flashes easily lead to stale binaries, silent compiler warnings, untraceable firmware versions, or bricked targets. This repo models the four automated CI/CD gates that catch those failures on every Git push:

1. **Build & Package (`scripts/build.py`):** Clean-compiles `firmware/sensor_node.c` with `-Wall -Wextra -Werror`, embeds the short Git commit SHA (`-DFW_VERSION`), computes SHA-256, and writes `build/manifest.json`.
2. **Integration Tests (`tests/test_integration.py`):** Tests the *exact* built artifact (never rebuilds) over stdin/stdout pipes, checks deadzone clamping and error handling, verifies corrupted-checksum rejection, and exports `build/test-results.xml` (JUnit XML).
3. **Flash & Verify (`scripts/flash.py`):** Verifies SHA-256 against `manifest.json`, backs up the previous `target_slot/firmware.bin`, atomically swaps in the new binary (`os.replace`), boots it for a `PING`/`VERSION` smoke check, and rolls back automatically if verification fails.
4. **CI/CD (`Jenkinsfile` & `.github/workflows/ci.yml`):** Runs all stages on every push/PR, publishes JUnit test results, and archives the binary + manifest.

## Firmware Protocol (`firmware/sensor_node.c`)

Simulates a microcontroller reading a 10-bit ADC (`0–1023`), applying endpoint deadzone clamping (`< 8 → 0`, `> 1015 → 1023`), and outputting an 8-bit PWM duty cycle (`0–255`) over a UART-style line interface:

- `PING` → `PONG`
- `VERSION` → `FW_VER <git_sha>`
- `READ <0..1023>` → `OK ADC=<raw> PWM=<duty>` (or `ERR INVALID_ADC`)
- `QUIT` → `BYE`

## Run Locally (Zero External Dependencies)

Requires `gcc`, `make`, and `python3` (stdlib only):

```bash
python3 scripts/build.py
python3 tests/test_integration.py
python3 scripts/flash.py
```

## Scope & Honest Boundaries

- **Simulated hardware:** The firmware compiles for the host CPU (`gcc`) and communicates over `stdin`/`stdout` instead of a physical UART/JTAG probe; `target_slot/` simulates a device flash slot.
- **Real DevOps practices:** Strict clean builds, Git commit traceability inside the binary, SHA-256 artifact integrity, artifact-only integration testing, JUnit XML reporting, post-flash smoke verification, and automatic rollback.
