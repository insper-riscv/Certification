# ACT4 simulation platform

🌐 [Português](../../pt-br/act4/platform.md) · [English](platform.md)

## 1. What runs

The top that cocotb simulates is `act_modular_top` (`tools/riscv_build/act/sim/`), which gives the modular top of the Platform (`Platform/src/simulation/modular_sim_top.vhd`) the ports the testbenches observe.

| Data memory model | Testbench | How it sees the verdict |
| :--- | :--- | :--- |
| Internal | `test_act.py` | Watches the write bus of the data memory |
| External | `test_act_sdram.py` | Reads `tohost` from the data chip through the debug port and, on a failure, prints the console |

## 2. Memory map

| Region | Start | Size |
| :--- | :--- | :--- |
| BOOT_MEMORY | `0x00000000` | 4 KB |
| Instruction memory | `0x00001000` | 1 MB minus 4 KB |
| Data memory | `0x00100000` | 1 MB |

The end of the data memory holds the console ring (`0x001FF000`), `tohost` (`0x001FFFE0`), `fromhost` (`0x001FFFE8`) and the console word (`0x001FFFF0`). Each ELF section is loaded at the address it runs from. The first 4 KB are the BOOT_MEMORY, with a stub that jumps to `0x00001000`; with `Smrnmi` the stub sets `mnstatus.NMIE` first. The `Zifencei-fence.i-00` test rewrites its own code and uses the variant with the test body in the data memory.

## 3. Target of one pair

| File | Content |
| :--- | :--- |
| `<target>.yaml` | Description of the core in the UDB, the RISC-V database |
| `sail.json` | Sail configuration |
| `rvmodel_macros.h` and `link.ld` | Macros and linker script, copied from `tools/riscv_build/act/template/` |
| `config.yaml` | VHDL sources, `config_pkg`, memories and the extension list of `certify` |

The extensions of the UDB and of Sail come from the constants of the `config_pkg`. RV32E profiles use `isa.base: e` and the `ilp32e` ABI. The published UDB does not declare the `E` extension, so the target carries `arch_overlay: rv32e`, and `sh tools/riscv_build/install_udb_overlay.sh` copies the extension from `tools/riscv_build/act/udb-overlay` into the `riscv-udb` package of ACT4.

## 4. Running a profile

```bash
uv sync
uv run python tools/riscv_build/gen_profiles.py --profile rv32im \
    --memory instr=int,data=int,icache=off,dcache=off --out build/target
riscv-tools --config build/target/config.yaml certify
```

A run needs about 6 GiB of RAM per simulation. The result is in `logs/certification/latest.log`.

---

Copyright 2026 Insper. Licensed under the [Apache License, Version 2.0](../../../LICENSE).
