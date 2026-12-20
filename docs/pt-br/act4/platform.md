# Plataforma de simulação do ACT4

🌐 [Português](platform.md) · [English](../../en/act4/platform.md)

## 1. O que roda

O topo que o cocotb simula é `act_modular_top` (`tools/riscv_build/act/sim/`), que dá ao topo modular do Platform (`Platform/src/simulation/modular_sim_top.vhd`) as portas observadas pelos testbenches.

| Modelo da memória de dados | Testbench | Como vê o veredito |
| :--- | :--- | :--- |
| Interna | `test_act.py` | Observa o barramento de escrita da memória de dados |
| Externa | `test_act_sdram.py` | Lê o `tohost` do chip de dados pela porta de depuração e, na reprovação, imprime o console |

## 2. Mapa de memória

| Região | Início | Tamanho |
| :--- | :--- | :--- |
| BOOT_MEMORY | `0x00000000` | 4 KB |
| Memória de instruções | `0x00001000` | 1 MB menos 4 KB |
| Memória de dados | `0x00100000` | 1 MB |

O fim da memória de dados guarda o anel do console (`0x001FF000`), o `tohost` (`0x001FFFE0`), o `fromhost` (`0x001FFFE8`) e a palavra do console (`0x001FFFF0`). Cada seção do ELF é carregada no endereço em que executa. Os primeiros 4 KB são a BOOT_MEMORY, com um trecho que salta para `0x00001000`; com `Smrnmi`, o trecho antes liga `mnstatus.NMIE`. O teste `Zifencei-fence.i-00` reescreve o próprio código e usa a variante com o corpo do teste na memória de dados.

## 3. Alvo de um par

| Arquivo | Conteúdo |
| :--- | :--- |
| `<alvo>.yaml` | Descrição do núcleo no UDB, a base de dados da RISC-V |
| `sail.json` | Configuração do Sail |
| `rvmodel_macros.h` e `link.ld` | Macros e linker script, copiados de `tools/riscv_build/act/template/` |
| `config.yaml` | Fontes VHDL, `config_pkg`, memórias e a lista de extensões do `certify` |

As extensões do UDB e do Sail saem das constantes do `config_pkg`. Os perfis de base RV32E usam `isa.base: e` e o ABI `ilp32e`. O UDB publicado não declara a extensão `E`, então o alvo traz `arch_overlay: rv32e`, e `sh tools/riscv_build/install_udb_overlay.sh` copia a extensão de `tools/riscv_build/act/udb-overlay` para o pacote `riscv-udb` do ACT4.

## 4. Como rodar um perfil

```bash
uv sync
uv run python tools/riscv_build/gen_profiles.py --profile rv32im \
    --memory instr=int,data=int,icache=off,dcache=off --out build/target
riscv-tools --config build/target/config.yaml certify
```

A execução precisa de cerca de 6 GiB de RAM por simulação. O resultado fica em `logs/certification/latest.log`.

---

Copyright 2026 Insper. Licenciado sob a [Apache License, Version 2.0](../../../LICENSE).
