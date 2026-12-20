# Arquivos do repositório

🌐 [Português](repository.md) · [English](../../en/act4/repository.md)

## 1. Pastas e arquivos

Um **alvo** ACT4 é o conjunto de arquivos que descreve à suíte o hardware testado. Os caminhos abaixo partem de `tools/riscv_build/`.

### 1.1. Alvos

| Caminho | Conteúdo |
| :--- | :--- |
| `act/template/` | Macros, linkers e `sail.json` de que todo alvo parte |
| `act/board-template/` | Modelo do alvo da placa |
| `act/udb-overlay/` | Extensão `E` que o UDB publicado não declara |
| `act/sim/` | Topo `act_modular_top` e testbenches que observam a palavra `tohost` do HTIF |

O **UDB** é a base de dados da RISC-V que descreve o hardware à suíte. O **HTIF** é a interface pela qual o programa de teste escreve o veredito na palavra `tohost`.

### 1.2. Configurações

| Arquivo | Conteúdo |
| :--- | :--- |
| `certification.yaml` | O que é certificado: perfis, camadas e variantes |
| `config.platform-*.yaml` | Uma por plataforma de placa ou de memória interna, escrita por `riscv-tools platform sync` e nunca editada à mão |

### 1.3. Scripts e testes

| Arquivo | Função |
| :--- | :--- |
| `gen_profiles.py` | Gera o alvo e o config de um par |
| `act_runs.py` | Lê as execuções de `certification.yaml` e do Platform |
| `act_target.py` | Monta o UDB, o Sail e o config a partir do `config_pkg` |
| `memory_models.py` | Diz quais modelos de memória o topo aceita |
| `act_matrix.py` | Monta a matriz de jobs dos workflows |
| `act_docs.py` | Escreve as tabelas da [matriz de certificação](matrix.md) |
| `act_inventory.py` | Confere a cobertura dos ELFs do ACT4 |
| `act_result.py` e `release_notes.py` | Montam o resultado e as notas do release |
| `install_udb_overlay.sh` | Instala o `act/udb-overlay/` no pacote `riscv-udb` do ACT4 |

A pasta `tests/`, na raiz, testa os geradores, os modelos de memória, a matriz e as notas do release com `uv run pytest tests`.

## 2. Imagem de execução

A imagem `ghcr.io/insper-riscv/ci-act4:latest`, do repositório [Infra](https://github.com/insper-riscv/Infra), traz o que a certificação usa.

| Item | Detalhe |
| :--- | :--- |
| Ferramentas | GCC RISC-V, Spike, Sail, GHDL, uv e o pacote Python `riscv-udb` do UDB |
| ACT4 | Checkout em `/opt/riscv-foundation/act4/riscv-arch-test` |
| Versão do ACT4 | Commit gravado em `/opt/riscv-foundation/act4/.tag` |
| Atualização | Diária, para o último commit do ACT4 com CI verde |

Os testes e o `riscv-udb` são sempre do mesmo commit do ACT4. Este repositório não fixa a versão da suíte nem guarda cópia dela.

## 3. Submódulo

O VHDL vem do submódulo [Platform](https://github.com/insper-riscv/Platform), que reúne o núcleo, as memórias, os periféricos, o SoC e as plataformas de teste.

---

Copyright 2026 Insper. Licenciado sob a [Apache License, Version 2.0](../../../LICENSE).
