# Scope and profiles

🌐 [Português](../../pt-br/act4/scope.md) · [English](scope.md)

## 1. What the certification does

The certification runs the ACT4 suite ([riscv-arch-test](https://github.com/riscv/riscv-arch-test)) against the Insper-RISC-V core, with Sail as the reference model, and reports the result. The workflows of this repository run in simulation only (cocotb and GHDL); the verdicts measured on the board are in [ACT4 on the board](board-results.md).

## 2. Layers

| Layer | What it certifies |
| :--- | :--- |
| RISC-V profiles | `RVI20U32`, `MC100-32` and `MC200-32` |
| Minimal profiles | Each extension with an ACT4 folder, on the `I` (32 registers) and `E` (16) bases |
| Full profiles | Every extension of the core turned on together, on both bases |

The [certification matrix](matrix.md) lists the profiles of each layer, the variants and the memory models. The [simulation platform](platform.md) describes the memories they run on.

---

Copyright 2026 Insper. Licensed under the [Apache License, Version 2.0](../../../LICENSE).
