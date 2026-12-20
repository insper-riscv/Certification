# Escopo e perfis

🌐 [Português](scope.md) · [English](../../en/act4/scope.md)

## 1. O que a certificação faz

A certificação roda a suíte ACT4 ([riscv-arch-test](https://github.com/riscv/riscv-arch-test)) contra o núcleo do Insper-RISC-V, com o Sail como modelo de referência, e reporta o resultado. Os workflows deste repositório rodam somente em simulação (cocotb e GHDL); os vereditos medidos na placa estão em [ACT4 na placa](board-results.md).

## 2. Camadas

| Camada | O que certifica |
| :--- | :--- |
| Perfis da RISC-V | `RVI20U32`, `MC100-32` e `MC200-32` |
| Perfis mínimos | Cada extensão com pasta no ACT4, nas bases `I` (32 registradores) e `E` (16) |
| Perfis completos | Todas as extensões do núcleo ligadas juntas, nas duas bases |

A [matriz de certificação](matrix.md) lista os perfis de cada camada, as variantes e os modelos de memória. A [plataforma de simulação](platform.md) descreve as memórias em que eles rodam.

---

Copyright 2026 Insper. Licenciado sob a [Apache License, Version 2.0](../../../LICENSE).
