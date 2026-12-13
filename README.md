# Certification

🌐 [Português](README.md) · [English](README.en.md)

Certificação do núcleo RISC-V RV32I e RV32E do Insper-RISC-V com a suíte oficial ACT4 ([riscv-arch-test](https://github.com/riscv/riscv-arch-test)), executada em simulação (cocotb/GHDL). Este repositório roda a suíte contra o núcleo e reporta o resultado; nunca executa na placa.

## 1. Documentação

- [AUTHORS.md](AUTHORS.md): autores com commits no repositório, com nome e conta do GitHub.
- [CONTRIBUTING.md](CONTRIBUTING.md): regras obrigatórias de contribuição, normas C23 e Python, regras de documentação e verificação antes de abrir Pull Request.
- [CITATION.cff](CITATION.cff): metadados para citação do software.
- [Matriz de certificação](docs/pt-br/act4/matrix.md): perfis, modelos de memória e workflows.
- [Plataforma de simulação](docs/pt-br/act4/platform.md): topo, mapa de memória e arquivos gerados.
- [Release](docs/pt-br/act4/release.md): como montar e publicar o registro de uma certificação.
- [ACT4 na placa](docs/pt-br/act4/board-results.md): vereditos na DE0-CV.
- [Relatório da Onda 0](docs/pt-br/act4/relatorio-onda-0.md): versões e resultados em simulação dessa onda.

## 2. Estrutura do Repositório

| Caminho | Conteúdo |
| :--- | :--- |
| `tools/riscv_build/act/rv32im-min/` | Alvo modelo do DUT na plataforma modular: `test_config.yaml`, o YAML do UDB, `rvmodel_macros.h`, `link.ld` e `link-ram.ld` (a variante do teste que reescreve o próprio código) |
| `tools/riscv_build/act/profile-*/` | 120 alvos versionados, um por perfil da matriz (UDB, configuração do Sail, `test_config.yaml` e linker), gerados por `tools/riscv_build/gen_profiles.py` |
| `tools/riscv_build/act/flash-*/` e `act/flash-ram-*/` | 60 e 30 alvos versionados dos perfis com Zifencei, com a ROM e a RAM atrás das caches (`flash-ram-*` roda o teste que reescreve o próprio código a partir da RAM), gerados por `gen_flash_profiles.py` |
| `tools/riscv_build/act/board-template/` e `act/udb-overlay/` | O modelo do alvo da placa (`link.ld`, `link-ram.ld` e `rvmodel_macros.h`) e a extensão `E` que o UDB publicado não declara, instalada por `install_udb_overlay.sh` |
| `tools/riscv_build/act/sim/` | O topo `act_modular_top` e os testbenches cocotb que observam a palavra HTIF `tohost` (`test_act.py` no barramento da RAM, `test_act_sdram.py` no chip de RAM) |
| `Insper-RISC-V/` | Submódulo com o núcleo, as memórias, os periféricos e os topos de simulação das plataformas, na versão que este repositório fixa |
| `tools/riscv_build/config.platform-*.yaml` | Configuração de cada plataforma (fontes VHDL, topo e mapa de memória), escrita por `riscv-tools platform sync` a partir do submódulo e nunca editada à mão |
| `tools/riscv_build/config.modular.yaml` | Plataforma modular de simulação (fontes VHDL, topo e mapa de memória), escrita por `gen_profiles.py` e nunca editada à mão |
| `tools/riscv_build/*.py` | Os geradores `gen_profiles.py` e `gen_flash_profiles.py`, com `target_gen.py`, `profile_params.py` e `memory_models.py` (modelos de memória que o topo aceita); `act_matrix.py` (a matriz de jobs), `act_docs.py` (os números de `matrix.md`), `act_inventory.py` (cobertura dos ELFs), `act_result.py` e `release_notes.py` (resultado e notas do release) |
| `tests/` | Testes de `pytest` dos geradores, dos modelos de memória, da matriz e das notas do release, sem simulação (`uv run pytest tests`) |
| `tools/riscv_build/config.yaml` | Estende `config.modular.yaml` e acrescenta a seção `act:` do alvo mínimo; `config.profile-*.yaml` (60) é a de cada perfil sem Zifencei, e `config.flash-*.yaml` (60) e `config.flash-ram-*.yaml` (30), a de cada perfil com Zifencei; todos são versionados |

Os testes do ACT4, as gems do UDB e o `make` vêm da imagem `ghcr.io/insper-riscv/ci-act4:latest`, que traz o checkout do ACT4 em `/opt/riscv-foundation/act4/riscv-arch-test` (a variável de ambiente `ACT4_DIR` troca o caminho). Os testes e as gems são sempre do mesmo commit do ACT4, que a imagem grava em `/opt/riscv-foundation/act4/.tag`. A imagem se atualiza todo dia para o último commit verde do ACT4, e este repositório não fixa versão alguma da suíte nem guarda cópia dela; o que ele versiona são os alvos de `tools/riscv_build/act/`.

O VHDL vem do submódulo [Insper-RISC-V](https://github.com/insper-riscv/Insper-RISC-V), que traz o `Core` (o processador), a `Memory` (as memórias), os `Peripherals` e os topos de simulação das plataformas. Os caminhos dos arquivos de configuração das plataformas começam por `Insper-RISC-V/`, a pasta do submódulo.

## 3. Escopo

A certificação cobre as bases `I` e `E` e as extensões `M`, `Zmmul`, `Zicsr`, `Zicntr`, `Zihpm`, `Zifencei`, `Zicclsm`, `Zimop`, `Zicond`, `Zihintntl` e `Zihintpause`; a lista de cada alvo fica em `act.extensions` na sua configuração. Os perfis de referência são as 120 combinações válidas das sete primeiras sobre as bases `I` (60 perfis, 32 registradores) e `E` (60 perfis, 16 registradores), lidas da matriz de perfis do Core (`profiles/matrix.yaml`). As quatro últimas entram pelos perfis mínimos. Cada perfil de referência tem seu próprio alvo, gerado por `tools/riscv_build/gen_profiles.py`. Todos rodam na plataforma modular de simulação, com ROM e RAM de 1 MB. Um perfil sem `Zifencei` roda com `riscv-tools --config tools/riscv_build/config.profile-<nome>.yaml certify`, com as memórias dentro do chip. Os perfis com `Zifencei` precisam das caches (de 4 kbit) e rodam com a ROM e a RAM atrás delas, por `tools/riscv_build/config.flash-<nome>.yaml`; os alvos `flash-ram-*` rodam o teste que reescreve o próprio código a partir da RAM. Os detalhes estão em [docs/pt-br/act4/platform.md](docs/pt-br/act4/platform.md).

## 4. Execução

```bash
git clone --recurse-submodules https://github.com/insper-riscv/Certification.git
cd Certification
uv sync
riscv-tools --config tools/riscv_build/config.yaml certify
```

As ferramentas vêm da imagem `ci-act4` do repositório [Infra](https://github.com/insper-riscv/Infra): GCC RISC-V, Spike, Sail, GHDL, uv e Ruby com Bundler e as gems do UDB do ACT4. O fluxo automático (`.github/workflows/certification.yml`) certifica os perfis mínimos de `tools/riscv_build/minimal_profiles.yaml` em todos os modelos de memória e cache que o topo modular aceita. Os dois workflows manuais, `certification-profiles.yml` (todos os perfis, com chave de confirmação) e `certification-profile.yml` (um perfil e um modelo), geram em `build/target/`, em tempo de execução e sem versionar, o alvo do par escolhido; os alvos e os `config.*.yaml` dos perfis da matriz são versionados. Os modelos, os perfis mínimos e o dimensionamento estão em [docs/pt-br/act4/matrix.md](docs/pt-br/act4/matrix.md). Como montar e publicar o release de uma certificação aprovada, com os logs anexados, está em [docs/pt-br/act4/release.md](docs/pt-br/act4/release.md).

---

Copyright 2026 Insper. Licenciado sob a [Apache License, Version 2.0](LICENSE).
