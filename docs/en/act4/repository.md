# Repository files

🌐 [Português](../../pt-br/act4/repository.md) · [English](repository.md)

## 1. Folders and files

An ACT4 **target** is the set of files that describes the hardware under test to the suite. The paths below start at `tools/riscv_build/`.

### 1.1. Targets

| Path | Content |
| :--- | :--- |
| `act/template/` | Macros, linkers and `sail.json` every target starts from |
| `act/board-template/` | Template of the board target |
| `act/udb-overlay/` | The `E` extension the published UDB does not declare |
| `act/sim/` | The `act_modular_top` top and the testbenches that watch the HTIF `tohost` word |

The **UDB** is the RISC-V database that describes the hardware to the suite. **HTIF** is the interface through which the test program writes its verdict in the `tohost` word.

### 1.2. Configurations

| File | Content |
| :--- | :--- |
| `certification.yaml` | What is certified: profiles, layers and variants |
| `config.platform-*.yaml` | One per board or internal memory platform, written by `riscv-tools platform sync` and never edited by hand |

### 1.3. Scripts and tests

| File | Role |
| :--- | :--- |
| `gen_profiles.py` | Generates the target and the config of one pair |
| `act_runs.py` | Reads the runs of `certification.yaml` and of the Platform |
| `act_target.py` | Builds the UDB, the Sail configuration and the config from the `config_pkg` |
| `memory_models.py` | Says which memory models the top accepts |
| `act_matrix.py` | Builds the job matrix of the workflows |
| `act_docs.py` | Writes the tables of the [certification matrix](matrix.md) |
| `act_inventory.py` | Checks the coverage of the ACT4 ELFs |
| `act_result.py` and `release_notes.py` | Build the result and the release notes |
| `install_udb_overlay.sh` | Installs `act/udb-overlay/` into the `riscv-udb` package of ACT4 |

The `tests/` folder at the root tests the generators, the memory models, the matrix and the release notes with `uv run pytest tests`.

## 2. Execution image

The `ghcr.io/insper-riscv/ci-act4:latest` image, from the [Infra](https://github.com/insper-riscv/Infra) repository, has what the certification uses.

| Item | Detail |
| :--- | :--- |
| Tools | RISC-V GCC, Spike, Sail, GHDL, uv and the `riscv-udb` Python package of the UDB |
| ACT4 | Checkout in `/opt/riscv-foundation/act4/riscv-arch-test` |
| ACT4 version | Commit recorded in `/opt/riscv-foundation/act4/.tag` |
| Update | Daily, to the latest ACT4 commit with a green CI |

The tests and `riscv-udb` are always of the same ACT4 commit. This repository pins no version of the suite and keeps no copy of it.

## 3. Submodule

The VHDL comes from the [Platform](https://github.com/insper-riscv/Platform) submodule, which gathers the core, the memories, the peripherals, the SoC and the test platforms.

---

Copyright 2026 Insper. Licensed under the [Apache License, Version 2.0](../../../LICENSE).
