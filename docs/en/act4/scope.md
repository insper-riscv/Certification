# Scope and profiles

🌐 [Português](../../pt-br/act4/scope.md) · [English](scope.md)

## 1. What the certification does

The certification runs the ACT4 suite ([riscv-arch-test](https://github.com/riscv/riscv-arch-test)) against the Insper-RISC-V core and reports the result. The workflows of this repository run in simulation only (cocotb and GHDL); the verdicts measured on the board are in [ACT4 on the board](board-results.md).

## 2. Bases and extensions

| Group | Items |
| :--- | :--- |
| Bases | `I` (32 registers) and `E` (16 registers) |
| Extensions of the reference profiles | `M`, `Zmmul`, `Zicsr`, `Zicntr`, `Zihpm`, `Zifencei`, `Zicclsm` |
| Extensions of the minimal profiles only | `Zimop`, `Zicond`, `Zihintntl`, `Zihintpause` |

The list of extensions of each target is in `act.extensions`, in its configuration.

## 3. Profiles

A **profile** is a base plus a set of extensions, such as `rv32im_zicntr`.

| Kind | Which ones | Source |
| :--- | :--- | :--- |
| Reference | The 120 valid combinations, 60 over each base | `profiles/matrix.yaml` of the Core |
| Minimal | The smallest profile that covers each test folder, and the full ones | `tools/riscv_build/minimal_profiles.yaml` |

Each reference profile has its own target, written by `tools/riscv_build/gen_profiles.py`. The [certification matrix](matrix.md) lists the minimal profiles and the memory models of each one. The [simulation platform](platform.md) describes the memories the profiles run on.

---

Copyright 2026 Insper. Licensed under the [Apache License, Version 2.0](../../../LICENSE).
