# Certification matrix: profiles and memory models

🌐 [Português](../../pt-br/act4/matrix.md) · [English](matrix.md)

## 1. What the matrix crosses

Each certification job is a (profile, memory model) pair, compared with Sail, the reference model of RISC-V International. The memory model says where the instruction and data memories of the simulation sit and which caches exist. The ACT4 target of the pair is generated at run time from the constants of the `config_pkg` the hardware uses, and none of it is versioned.

`tools/riscv_build/certification.yaml` lists what runs. There are <!-- gen:jobs -->139<!-- /gen --> jobs today.

## 2. The three layers

### 2.1. RISC-V profiles

Each one is a platform of `Platform/src/test`, with the `riscv_profile` that the Tools and the elaboration check. The `runs.json` of the platform says on which memories it runs.

<!-- gen:profile -->
| Profile | Extensions or platform | Jobs |
| :--- | :--- | ---: |
| `rvi20u32` | `src/test/RVI20U32` | 1 |
| `mc100_32` | `src/test/MC100-32` | 1 |
| `mc200_32` | `src/test/MC200-32` | 1 |
<!-- /gen -->

### 2.2. Minimal profiles

For each ACT4 test folder, the smallest profile whose extensions contain the `REQUIRED_EXTENSIONS` of its tests, on the I and E bases. They run on the modular platform. The PMP profiles execute and protect the data memory, which the fetch only reaches through the instruction cache, so they run with both memories external only.

<!-- gen:minimal -->
| Profile | Extensions or platform | Jobs |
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

### 2.3. Full profiles

Every extension of the core turned on at once, on the I and E bases. The run with both memories external adds Zifencei and carries the `_zifencei` suffix.

<!-- gen:full -->
| Profile | Extensions or platform | Jobs |
| :--- | :--- | ---: |
| `rv32im_full` | `src/test/FULL_I` | 3 |
| `rv32im_full_zifencei` | `src/test/FULL_I` | 1 |
| `rv32em_full` | `src/test/FULL_E` | 3 |
| `rv32em_full_zifencei` | `src/test/FULL_E` | 1 |
<!-- /gen -->

### 2.4. Variants

Each multiplier implementation (`MUL_IMPL`, `MUL_RADIX`, `MUL_STAGES`), the radix 4 divider (`DIV_RADIX`) and the 23-bit address (`ADDR_BITS`). The ACT4 program takes 2 MB of memory, so it does not fit an address below 22 bits; narrower widths are covered by the simulation of the Platform. The narrow variant keeps the UART only, right after the data memory, without interrupts, and has access faults on.

<!-- gen:variant -->
| Profile | Extensions or platform | Jobs |
| :--- | :--- | ---: |
| `mul_asic_iter` | RV32I, M, `MUL_IMPL=ASIC_ITER`, `MUL_RADIX=2` | 1 |
| `mul_asic_iter_radix4` | RV32I, M, `MUL_IMPL=ASIC_ITER`, `MUL_RADIX=4` | 1 |
| `mul_asic_tree` | RV32I, M, `MUL_IMPL=ASIC_TREE`, `MUL_STAGES=3` | 1 |
| `mul_asic_synth` | RV32I, M, `MUL_IMPL=ASIC_SYNTH`, `MUL_STAGES=1` | 1 |
| `div_radix4` | RV32I, M, `DIV_RADIX=4` | 1 |
| `addr23` | RV32I, M, Zicsr, Zicntr, Zihpm, `ADDR_BITS=23` | 2 |
| `addr23_zifencei` | RV32I, M, Zicsr, Zicntr, Zihpm, Zifencei, `ADDR_BITS=23` | 1 |
<!-- /gen -->

## 3. Memory models

The choice has four axes, in the `--memory` syntax of `riscv-tools`: `instr` and `data` (`int` or `ext`), `icache` and `dcache` (`on` or `off`). The `modular_sim_top` top only builds a cache over the external memory it serves, and an external memory only answers through its cache:

$$\text{icache} \iff \text{instr} = \text{ext}, \qquad \text{dcache} \iff \text{data} = \text{ext}$$

Four models are left. Zifencei runs with both memories external only, because its test rewrites its own code from the data memory. For the same reason the PMP tests, which execute code in the data memory, only join the runs with both memories external; in the others the `PMP` folder leaves the `certify` list.

## 4. Extensions without an ACT4 folder

`Zcmp`, `Zcmt`, `Zilsd`, `Zclsd`, `Ztso`, `Sscofpmf`, `Smepmp`, `Smrnmi`, `U` mode (outside the PMP tests), `Sdext` and `Sdtrig` have no tests of their own in ACT4. The full profiles elaborate all of them but `Sdext` and `Sdtrig` together with the rest, which checks that they do not change the tested behaviour. Each one is proven outside this repository.

| Extension | Where it is proven |
| :--- | :--- |
| `Zcmp`, `Zcmt`, `Zilsd`, `Zclsd` | Directed tests and Spike comparison in the Core, programs in the Platform |
| `Ztso` | Core and Memory tests of the access order |
| `Sscofpmf`, `Smepmp`, `Smrnmi`, `U` | Directed tests, Spike comparison and formal proofs in the Core |
| `Sdext`, `Sdtrig` | `riscv-tests/debug` on the `src/test/DEBUG` platform of the Platform |

## 5. Generating the target of one pair

```bash
uv run python tools/riscv_build/gen_profiles.py --profile rv32i_zimop \
    --memory instr=ext,data=int,icache=on,dcache=off --out build/target --jobs 4
riscv-tools --config build/target/config.yaml certify
```

| Option | Effect |
| :--- | :--- |
| `--profile` | Name of a run of `certification.yaml` |
| `--memory` | One of the models it runs on |
| `--out` | Folder that receives `act/<target>/` and `config.yaml` |
| `--jobs` | Parallelism of the ACT4 `make`; zero is automatic |

RV32E profiles need `sh tools/riscv_build/install_udb_overlay.sh` first.

## 6. Workflows

| Workflow | Trigger | Crosses |
| :--- | :--- | :--- |
| `certification (ACT4)` | `pull_request`, `push` to `main` and manual | Every run |
| `certification (ACT4, all profiles and memory models)` | Manual, with a key | Every run, filtered by `memory` and `only` |
| `certification (ACT4, one profile and memory model)` | Manual | One profile and one model |

The `act4` job runs on the self-hosted runners labeled `cert`, or on `ubuntu-26.04` when the organization variable `RUNNERS_CERT` is `hosted` or the pull request comes from a fork.

---

Copyright 2026 Insper. Licensed under the [Apache License, Version 2.0](../../../LICENSE).
