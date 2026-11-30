# Embedded CI/CD Automation Toolkit

A small end-to-end demo of an embedded software integration workflow: a
simulated sensor-node firmware, Python build/flash automation, integration
tests, and a Jenkins/GitHub Actions CI/CD pipeline.

## What it demonstrates

- Python scripting for build and device-flash automation.
- Jenkins pipeline (Jenkinsfile) and GitHub Actions workflow for CI/CD.
- Integration tests for embedded software after build.
- Git-based source control and reproducible builds.

## Layout

- `firmware/` - C source for the simulated sensor node plus Makefile.
- `scripts/` - Python build and flash-simulation scripts.
- `tests/` - Python integration tests (unittest).
- `Jenkinsfile` - Jenkins declarative pipeline.
- `.github/workflows/ci.yml` - GitHub Actions pipeline.

## Run locally

```bash
python3 scripts/build.py
python3 -m unittest tests.test_integration -v
python3 scripts/flash_sim.py
```
