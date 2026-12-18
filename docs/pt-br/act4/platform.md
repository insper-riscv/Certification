# Plataforma de simulação do ACT4

🌐 [Português](platform.md) · [English](../../en/act4/platform.md)

## 1. O que roda

Os 120 perfis de referência da matriz do Core (`Insper-RISC-V/Platform/Core/profiles/matrix.yaml`) rodam na plataforma modular de simulação do Insper-RISC-V (`src/simulation/modular`). O topo que o cocotb simula é `act_modular_top` (`tools/riscv_build/act/sim/`), que dá ao topo modular as portas observadas pelos testbenches.

| Grupo | Perfis | Modelo | Memória de instruções | Memória de dados | Testbench |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Sem Zifencei | 60 | `integrated` | 1 MB dentro do chip | 1 MB dentro do chip | `test_act.py` observa o barramento de escrita da memória de dados |
| Com Zifencei | 60 | `external` | 1 MB atrás da cache de instruções de 4 kbit | 1 MB atrás da cache de dados de 4 kbit | `test_act_sdram.py` lê o `tohost` do chip de dados pela porta de depuração |

## 2. Mapa de memória

| Região | Início | Tamanho |
| :--- | :--- | :--- |
| BOOT_MEMORY | `0x00000000` | 4 KB |
| Memória de instruções | `0x00001000` | 1 MB menos 4 KB |
| Memória de dados | `0x00100000` | 1 MB |

As três palavras do HTIF ficam no fim da memória de dados, em `0x001FFFE0` (`tohost`), `0x001FFFE8` (`fromhost`) e `0x001FFFF0` (console). O ELF de cada teste carrega cada seção no endereço em que ela executa. Os primeiros 4 KB do ELF são a BOOT_MEMORY, com um trecho que salta para `0x00001000`, e o restante do código é a memória de instruções. Nos perfis com Zifencei, o teste `Zifencei-fence.i-00` reescreve o próprio código e usa a variante `flash-ram`, com o corpo do teste na memória de dados.

## 3. Arquivos gerados

| Arquivo | Gerador |
| :--- | :--- |
| `tools/riscv_build/config.platform-*.yaml` | `riscv-tools platform sync`, a partir do submódulo |
| `tools/riscv_build/config.modular.yaml` | `gen_profiles.py`, com as fontes do `config.yaml` da plataforma modular do submódulo (`src/simulation/modular`) |
| `tools/riscv_build/act/profile-*/` e `config.profile-*.yaml` | `gen_profiles.py`, um por perfil da matriz |
| `tools/riscv_build/act/flash-*/`, `act/flash-ram-*/` e `config.flash-*.yaml` | `gen_flash_profiles.py`, um por perfil com Zifencei |
| `build/target/` (alvo de um perfil e de um modelo de memória) | `gen_profiles.py --profile ... --memory ... --out ...`, em tempo de execução e sem versionar; veja [a matriz de certificação](matrix.md) |

Os alvos de `act/profile-*/` (120), `act/flash-*/` (60) e `act/flash-ram-*/` (30) e os `config.profile-*.yaml` (60), `config.flash-*.yaml` (60) e `config.flash-ram-*.yaml` (30) são versionados; os geradores só os reescrevem quando a matriz do Core ou o gerador muda. Em tempo de execução e sem versionar fica só o `build/target/`.

Os perfis de base RV32E (`rv32e*` e `rv32em*`) usam `isa.base: e`, o genérico `RVE` e o ABI `ilp32e`. O UDB publicado não declara a extensão `E`, então o UDB desses perfis traz `arch_overlay: rv32e`, e `sh tools/riscv_build/install_udb_overlay.sh` copia a extensão da pasta `tools/riscv_build/act/udb-overlay` para os dados do pacote Python `riscv-udb` que o ACT4 usa em `ci-act4`, antes do `certify`, porque o ACT4 abre o UDB sem receber diretório de overlay.

## 4. Como rodar um perfil

```bash
uv sync
uv run python tools/riscv_build/gen_profiles.py --profile rv32im \
    --memory instr=int,data=int,icache=off,dcache=off --out build/target
riscv-tools --config build/target/config.yaml certify
```

As opções `--profile` e `--memory` estão na seção 4 da [matriz de certificação](matrix.md).

A execução precisa do limite de pilha elevado, que o `certify` ajusta, e de cerca de 6 GiB de RAM por simulação. O resultado fica em `logs/certification/latest.log`.

---

Copyright 2026 Insper. Licenciado sob a [Apache License, Version 2.0](../../../LICENSE).
