# Certification

🌐 [Português](README.md) · [English](README.en.md)

Certification is the repository that certifies the RISC-V core of [Platform](https://github.com/insper-riscv/Platform), the base of Insper-RISC-V, with the official ACT4 suite, in simulation.

The [ACT4](https://github.com/riscv/riscv-arch-test) suite holds the architectural tests of RISC-V International. Each test runs on the simulated core (cocotb and GHDL) and ends as passed or failed.

## 1. What is in the repository

### 1.1. What is certified

| Layer | What it certifies |
| :--- | :--- |
| RISC-V profiles | `RVI20U32`, `MC100-32` and `MC200-32` |
| Minimal profiles | Each extension with ACT4 tests, on the `I` (32 registers) and `E` (16) bases |
| Full profiles | Every extension of the core turned on together, on both bases |

A **profile** is a base plus a set of extensions, such as `rv32im_zicntr`. A **memory model** says whether the instruction and data memories sit inside or outside the chip.

### 1.2. Folders

| Folder | Contents |
| :--- | :--- |
| `tools/riscv_build/` | ACT4 generators and configurations |
| `tools/riscv_build/act/sim/` | Simulated VHDL top and cocotb testbenches |
| `tests/` | Tests of the generators, with no simulation |
| `docs/` | Documentation in Portuguese and English |
| [`Platform`](https://github.com/insper-riscv/Platform) | Submodule with the core, the memories, the peripherals and the test platforms |

### 1.3. Certification in CI

| Workflow | Trigger | What it certifies |
| :--- | :--- | :--- |
| `certification.yml` | Pull Request, push to `main` and manual | Every layer |
| `certification-profiles.yml` | Manual, with a key | Every layer, filtered |
| `certification-profile.yml` | Manual | One profile on one memory model |

## 2. How to certify a profile

Clone the repository and open a container of the `ci-act4` image, which already has the compiler, the simulator and ACT4.

```bash
git clone --recurse-submodules https://github.com/insper-riscv/Certification.git
cd Certification
docker run --rm -it -v "$PWD":/work -w /work ghcr.io/insper-riscv/ci-act4:latest bash
```

Inside the container, generate the target of the profile and run the certification.

```bash
uv sync
uv run python tools/riscv_build/gen_profiles.py --profile rv32i \
    --memory instr=int,data=int,icache=off,dcache=off --out build/target
riscv-tools --config build/target/config.yaml certify
```

The `--profile` option selects the profile and `--memory` selects the model. The result is in `logs/certification/latest.log`.

The tests of the generators need no simulation.

```bash
uv run pytest tests
```

## 3. Where to start

| I want to... | Read |
| :--- | :--- |
| Know what is certified | [Scope and profiles](docs/en/act4/scope.md) |
| Certify another profile or memory model | [Certification matrix](docs/en/act4/matrix.md) |
| Understand the simulated hardware | [Simulation platform](docs/en/act4/platform.md) |
| Contribute to the repository | [Contribution guide](CONTRIBUTING.en.md) |
| See every document | [Documentation index](docs/en/README.md) |

---

Copyright 2026 Insper. Licensed under the [Apache License, Version 2.0](LICENSE).
