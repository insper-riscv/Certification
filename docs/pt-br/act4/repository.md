# Arquivos do repositório

🌐 [Português](repository.md) · [English](../../en/act4/repository.md)

## 1. Pastas e arquivos

Um **alvo** ACT4 é o conjunto de arquivos que descreve à suíte o hardware testado. Os caminhos abaixo partem de `tools/riscv_build/`.

### 1.1. Alvos

| Caminho | Conteúdo |
| :--- | :--- |
| `act/rv32im-min/` | Alvo modelo na plataforma modular, com o YAML do UDB, macros e linkers |
| `act/profile-*/` | Um alvo versionado por perfil de referência (120) |
| `act/flash-*/` | Alvos dos perfis com Zifencei, com as duas memórias externas (60) |
| `act/flash-ram-*/` | Alvos do teste que reescreve o próprio código na memória de dados (30) |
| `act/board-template/` | Modelo do alvo da placa |
| `act/udb-overlay/` | Extensão `E` que o UDB publicado não declara |
| `act/sim/` | Topo `act_modular_top` e testbenches que observam a palavra `tohost` do HTIF |

O **UDB** é a base de dados da RISC-V que descreve o hardware à suíte. O **HTIF** é a interface pela qual o programa de teste escreve o veredito na palavra `tohost`.

### 1.2. Configurações

Nenhum destes arquivos é editado à mão, exceto `config.yaml`.

| Arquivo | Conteúdo |
| :--- | :--- |
| `config.yaml` | Alvo mínimo (`I`, `M` e `Zicsr`) sobre a plataforma modular |
| `config.modular.yaml` | Fontes VHDL, topo e mapa de memória da plataforma modular |
| `config.profile-*.yaml` | Um por perfil sem Zifencei (60) |
| `config.flash-*.yaml` | Um por perfil com Zifencei (60) |
| `config.flash-ram-*.yaml` | Um por perfil cujo teste reescreve o código na memória de dados (30) |
| `config.platform-*.yaml` | Uma por plataforma, escrita por `riscv-tools platform sync` |
| `minimal_profiles.yaml` | Perfis mínimos do workflow automático |

### 1.3. Scripts e testes

| Arquivo | Função |
| :--- | :--- |
| `gen_profiles.py` | Escreve os alvos e as configurações dos perfis |
| `gen_flash_profiles.py` | Escreve os alvos com memórias externas |
| `target_gen.py` e `profile_params.py` | Montam os arquivos de um alvo |
| `memory_models.py` | Diz quais modelos de memória o topo aceita |
| `act_matrix.py` | Monta a matriz de jobs dos workflows |
| `act_docs.py` | Calcula os números da [matriz de certificação](matrix.md) |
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

O VHDL vem do submódulo [Insper-RISC-V](https://github.com/insper-riscv/Insper-RISC-V), que reúne o núcleo, as memórias, os periféricos e os topos de simulação. Os caminhos nas configurações das plataformas começam por `Insper-RISC-V/`.

---

Copyright 2026 Insper. Licenciado sob a [Apache License, Version 2.0](../../../LICENSE).
