# Matriz de certificação: perfis e modelos de memória

🌐 [Português](matrix.md) · [English](../../en/act4/matrix.md)

## 1. O que a matriz cruza

Cada job de certificação é um par (perfil, modelo de memória), comparado com o Sail, o modelo de referência da RISC-V International. O modelo de memória diz onde ficam as memórias de instruções e de dados da simulação e quais caches existem. O alvo ACT4 do par é gerado em tempo de execução a partir das constantes do `config_pkg` que o hardware usa, e nada dele é versionado.

`tools/riscv_build/certification.yaml` lista o que roda. Hoje são <!-- gen:jobs -->139<!-- /gen --> jobs.

## 2. As três camadas

### 2.1. Perfis da RISC-V

Cada um é uma plataforma de `Platform/src/test`, com o `riscv_profile` que o Tools e a elaboração conferem. O `runs.json` da plataforma diz em que memórias ele roda.

<!-- gen:profile -->
| Perfil | Extensões ou plataforma | Jobs |
| :--- | :--- | ---: |
| `rvi20u32` | `src/test/RVI20U32` | 1 |
| `mc100_32` | `src/test/MC100-32` | 1 |
| `mc200_32` | `src/test/MC200-32` | 1 |
<!-- /gen -->

### 2.2. Perfis mínimos

Para cada pasta de testes do ACT4, o menor perfil cujas extensões contêm o `REQUIRED_EXTENSIONS` dos testes dela, nas bases I e E. Rodam na plataforma modular. Os perfis do PMP executam e protegem a memória de dados, que a busca só alcança pela cache de instruções, e por isso rodam só com as duas memórias externas.

<!-- gen:minimal -->
| Perfil | Extensões ou plataforma | Jobs |
| :--- | :--- | ---: |
| `rv32i` | RV32I | 4 |
| `rv32im` | RV32I, M | 4 |
| `rv32i_zmmul` | RV32I, Zmmul | 4 |
| `rv32i_zicsr` | RV32I, Zicsr | 4 |
| `rv32i_zicntr` | RV32I, Zicsr, Zicntr | 4 |
| `rv32i_zihpm` | RV32I, Zicsr, Zihpm | 4 |
| `rv32i_zicclsm` | RV32I, Zicclsm, Zca | 4 |
| `rv32i_zifencei` | RV32I, Zifencei | 1 |
| `rv32i_zimop` | RV32I, Zimop | 4 |
| `rv32i_zicond` | RV32I, Zicond | 4 |
| `rv32i_zihintntl` | RV32I, Zihintntl, Zca | 4 |
| `rv32i_zihintpause` | RV32I, Zihintpause | 4 |
| `rv32i_zca` | RV32I, Zca | 4 |
| `rv32i_zcb` | RV32I, Zca, Zcb, Zbb, Zmmul | 4 |
| `rv32i_zcmop` | RV32I, Zca, Zcmop | 4 |
| `rv32i_zba` | RV32I, Zba | 4 |
| `rv32i_zbb` | RV32I, Zbb | 4 |
| `rv32i_zbs` | RV32I, Zbs | 4 |
| `rv32i_zbc` | RV32I, Zbc | 4 |
| `rv32i_zbkc` | RV32I, Zbkc | 4 |
| `rv32i_zbkb` | RV32I, Zbkb | 4 |
| `rv32i_zbkx` | RV32I, Zbkx | 4 |
| `rv32i_pmp` | RV32I, Zicsr, `PRIV_PMP_ENTRIES=16` | 1 |
| `rv32i_pmp_u` | RV32I, Zicsr, `PRIV_PMP_ENTRIES=16`, `ISA_U=true` | 1 |
| `rv32i_pmp_zca` | RV32I, Zicsr, Zca, Zcb, `PRIV_PMP_ENTRIES=16` | 1 |
| `rv32e` | RV32E | 4 |
| `rv32em` | RV32E, M | 4 |
| `rv32e_zmmul` | RV32E, Zmmul | 4 |
| `rv32e_zca` | RV32E, Zca | 4 |
| `rv32e_zcb` | RV32E, Zca, Zcb, Zbb, Zmmul | 4 |
| `rv32e_zba` | RV32E, Zba | 4 |
| `rv32e_zbb` | RV32E, Zbb | 4 |
| `rv32e_zbs` | RV32E, Zbs | 4 |
<!-- /gen -->

### 2.3. Perfis completos

Todas as extensões do núcleo ligadas ao mesmo tempo, nas bases I e E. A execução com as duas memórias externas acrescenta o Zifencei e tem o sufixo `_zifencei`.

<!-- gen:full -->
| Perfil | Extensões ou plataforma | Jobs |
| :--- | :--- | ---: |
| `rv32im_full` | `src/test/FULL_I` | 3 |
| `rv32im_full_zifencei` | `src/test/FULL_I` | 1 |
| `rv32em_full` | `src/test/FULL_E` | 3 |
| `rv32em_full_zifencei` | `src/test/FULL_E` | 1 |
<!-- /gen -->

### 2.4. Variantes

Cada implementação do multiplicador (`MUL_IMPL`, `MUL_RADIX`, `MUL_STAGES`), o divisor em base 4 (`DIV_RADIX`) e o endereço de 23 bits (`ADDR_BITS`). O programa do ACT4 ocupa 2 MB de memória, então ele não cabe em um endereço menor que 22 bits; larguras menores são cobertas pela simulação do Platform. Na variante estreita fica só a UART, depois da memória de dados, sem interrupções, e as falhas de acesso ficam ligadas.

<!-- gen:variant -->
| Perfil | Extensões ou plataforma | Jobs |
| :--- | :--- | ---: |
| `mul_asic_iter` | RV32I, M, `MUL_IMPL=ASIC_ITER`, `MUL_RADIX=2` | 1 |
| `mul_asic_iter_radix4` | RV32I, M, `MUL_IMPL=ASIC_ITER`, `MUL_RADIX=4` | 1 |
| `mul_asic_tree` | RV32I, M, `MUL_IMPL=ASIC_TREE`, `MUL_STAGES=3` | 1 |
| `mul_asic_synth` | RV32I, M, `MUL_IMPL=ASIC_SYNTH`, `MUL_STAGES=1` | 1 |
| `div_radix4` | RV32I, M, `DIV_RADIX=4` | 1 |
| `addr23` | RV32I, M, Zicsr, Zicntr, Zihpm, `ADDR_BITS=23` | 2 |
| `addr23_zifencei` | RV32I, M, Zicsr, Zicntr, Zihpm, Zifencei, `ADDR_BITS=23` | 1 |
<!-- /gen -->

## 3. Modelos de memória

A escolha tem quatro eixos, na sintaxe `--memory` do `riscv-tools`: `instr` e `data` (`int` ou `ext`), `icache` e `dcache` (`on` ou `off`). O topo `modular_sim_top` só monta uma cache sobre a memória externa que ela serve, e a memória externa só responde pela cache:

$$\text{icache} \iff \text{instr} = \text{ext}, \qquad \text{dcache} \iff \text{data} = \text{ext}$$

Sobram quatro modelos. O Zifencei roda só com as duas memórias externas, porque o teste dele reescreve o próprio código a partir da memória de dados. Pela mesma razão, os testes de PMP, que executam código na memória de dados, só entram nas execuções com as duas memórias externas; nas outras, a pasta `PMP` sai da lista do `certify`.

## 4. Extensões sem pasta no ACT4

`Zcmp`, `Zcmt`, `Zilsd`, `Zclsd`, `Ztso`, `Sscofpmf`, `Smepmp`, `Smrnmi`, o modo `U` (fora dos testes de PMP), `Sdext` e `Sdtrig` não têm testes próprios no ACT4. Os perfis completos elaboram todas, menos `Sdext` e `Sdtrig`, junto com as demais, o que confere que elas não alteram o comportamento testado. A prova de cada uma é feita fora deste repositório.

| Extensão | Onde é provada |
| :--- | :--- |
| `Zcmp`, `Zcmt`, `Zilsd`, `Zclsd` | Testes dirigidos e comparação com o Spike no Core, programas no Platform |
| `Ztso` | Testes do Core e do Memory sobre a ordem dos acessos |
| `Sscofpmf`, `Smepmp`, `Smrnmi`, `U` | Testes dirigidos, comparação com o Spike e provas formais no Core |
| `Sdext`, `Sdtrig` | `riscv-tests/debug` na plataforma `src/test/DEBUG` do Platform |

## 5. Gerar o alvo de um par

```bash
uv run python tools/riscv_build/gen_profiles.py --profile rv32i_zimop \
    --memory instr=ext,data=int,icache=on,dcache=off --out build/target --jobs 4
riscv-tools --config build/target/config.yaml certify
```

| Opção | Efeito |
| :--- | :--- |
| `--profile` | Nome de uma execução de `certification.yaml` |
| `--memory` | Um dos modelos em que ela roda |
| `--out` | Pasta que recebe `act/<alvo>/` e `config.yaml` |
| `--jobs` | Paralelismo do `make` do ACT4; zero é automático |

Os perfis de base RV32E precisam antes do `sh tools/riscv_build/install_udb_overlay.sh`.

## 6. Workflows

| Workflow | Disparo | Cruza |
| :--- | :--- | :--- |
| `certification (ACT4)` | `pull_request`, `push` na `main` e manual | Todas as execuções |
| `certification (ACT4, all profiles and memory models)` | Manual, com chave | Todas as execuções, filtradas por `memory` e `only` |
| `certification (ACT4, one profile and memory model)` | Manual | Um perfil e um modelo |

O job `act4` roda nos runners self-hosted com o rótulo `cert`, ou em `ubuntu-26.04` quando a variável da organização `RUNNERS_CERT` vale `hosted` ou o pull request vem de um fork.

---

Copyright 2026 Insper. Licenciado sob a [Apache License, Version 2.0](../../../LICENSE).
