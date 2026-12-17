# Repository files

🌐 [Português](../../pt-br/act4/repository.md) · [English](repository.md)

## 1. Folders and files

An ACT4 **target** is the set of files that describes the hardware under test to the suite. The paths below start at `tools/riscv_build/`.

### 1.1. Targets

| Path | Contents |
| :--- | :--- |
| `act/rv32im-min/` | Model target on the modular platform, with the UDB YAML, macros and linkers |
| `act/profile-*/` | One versioned target per reference profile (120) |
| `act/flash-*/` | Targets of the profiles with Zifencei, with both memories external (60) |
| `act/flash-ram-*/` | Targets of the test that rewrites its own code in data memory (30) |
| `act/board-template/` | Template of the board target |
| `act/udb-overlay/` | The `E` extension that the published UDB does not declare |
| `act/sim/` | `act_modular_top` top and testbenches that watch the HTIF `tohost` word |

The **UDB** is the RISC-V database that describes the hardware to the suite. The **HTIF** is the interface through which the test program writes its verdict to the `tohost` word.

### 1.2. Configurations

None of these files is edited by hand, except `config.yaml`.

| File | Contents |
| :--- | :--- |
| `config.yaml` | Minimal target (`I`, `M` and `Zicsr`) on the modular platform |
| `config.modular.yaml` | VHDL sources, top and memory map of the modular platform |
| `config.profile-*.yaml` | One per profile without Zifencei (60) |
| `config.flash-*.yaml` | One per profile with Zifencei (60) |
| `config.flash-ram-*.yaml` | One per profile whose test rewrites code in data memory (30) |
| `config.platform-*.yaml` | One per platform, written by `riscv-tools platform sync` |
| `minimal_profiles.yaml` | Minimal profiles of the automatic workflow |

### 1.3. Scripts and tests

| File | Role |
| :--- | :--- |
| `gen_profiles.py` | Writes the targets and configurations of the profiles |
| `gen_flash_profiles.py` | Writes the targets with external memories |
| `target_gen.py` and `profile_params.py` | Build the files of a target |
| `memory_models.py` | Says which memory models the top accepts |
| `act_matrix.py` | Builds the job matrix of the workflows |
| `act_docs.py` | Computes the numbers of the [certification matrix](matrix.md) |
| `act_inventory.py` | Checks the coverage of the ACT4 ELFs |
| `act_result.py` and `release_notes.py` | Build the result and the release notes |
| `install_udb_overlay.sh` | Installs `act/udb-overlay/` in the `riscv-udb` package of ACT4 |

The `tests/` folder, at the root, tests the generators, the memory models, the matrix and the release notes with `uv run pytest tests`.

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

The VHDL comes from the [Insper-RISC-V](https://github.com/insper-riscv/Insper-RISC-V) submodule, which holds the core, the memories, the peripherals and the simulation tops. The paths in the platform configurations start with `Insper-RISC-V/`.

---

Copyright 2026 Insper. Licensed under the [Apache License, Version 2.0](../../../LICENSE).
