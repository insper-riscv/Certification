# Escopo e perfis

🌐 [Português](scope.md) · [English](../../en/act4/scope.md)

## 1. O que a certificação faz

A certificação roda a suíte ACT4 ([riscv-arch-test](https://github.com/riscv/riscv-arch-test)) contra o núcleo do Insper-RISC-V e reporta o resultado. Os workflows deste repositório rodam somente em simulação (cocotb e GHDL); os vereditos medidos na placa estão em [ACT4 na placa](board-results.md).

## 2. Bases e extensões

| Grupo | Itens |
| :--- | :--- |
| Bases | `I` (32 registradores) e `E` (16 registradores) |
| Extensões dos perfis de referência | `M`, `Zmmul`, `Zicsr`, `Zicntr`, `Zihpm`, `Zifencei`, `Zicclsm` |
| Extensões só dos perfis mínimos | `Zimop`, `Zicond`, `Zihintntl`, `Zihintpause` |

A lista de extensões de cada alvo fica em `act.extensions`, na configuração dele.

## 3. Perfis

Um **perfil** é uma base mais um conjunto de extensões, como `rv32im_zicntr`.

| Tipo | Quais são | Origem |
| :--- | :--- | :--- |
| Referência | As 120 combinações válidas, 60 sobre cada base | `profiles/matrix.yaml` do Core |
| Mínimo | O menor perfil que cobre cada pasta de testes, e os completos | `tools/riscv_build/minimal_profiles.yaml` |

Cada perfil de referência tem um alvo próprio, escrito por `tools/riscv_build/gen_profiles.py`. A [matriz de certificação](matrix.md) lista os perfis mínimos e os modelos de memória de cada um. A [plataforma de simulação](platform.md) descreve as memórias em que os perfis rodam.

---

Copyright 2026 Insper. Licenciado sob a [Apache License, Version 2.0](../../../LICENSE).
