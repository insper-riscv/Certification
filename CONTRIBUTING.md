# Guia de Contribuição

🌐 [Português](CONTRIBUTING.md) · [English](CONTRIBUTING.en.md)

Este documento define as regras de contribuição ao repositório `Certification`. As regras de código por linguagem e as regras comuns estão nos guias da organização; aqui ficam só as regras que são deste repositório.

## 1. Guias da Organização

As regras comuns (idioma, supressões, segredos e verificação) estão no [README dos guias](https://github.com/insper-riscv/.github/blob/main/contributing/README.md). Os guias das linguagens que este repositório usa são:

| Linguagem | Onde é usada | Guia |
| :--- | :--- | :--- |
| Python | `tools/riscv_build/` e `tests/` | [python.md](https://github.com/insper-riscv/.github/blob/main/contributing/pt-br/python.md) |
| VHDL | `tools/riscv_build/act/sim/act_modular_top.vhd` | [vhdl.md](https://github.com/insper-riscv/.github/blob/main/contributing/pt-br/vhdl.md) |
| C | `rvmodel_macros.h` dos alvos | [c.md](https://github.com/insper-riscv/.github/blob/main/contributing/pt-br/c.md) |
| Bash | `tools/riscv_build/install_udb_overlay.sh` | [bash.md](https://github.com/insper-riscv/.github/blob/main/contributing/pt-br/bash.md) |
| Markdown | Todo `.md` | [markdown.md](https://github.com/insper-riscv/.github/blob/main/contributing/pt-br/markdown.md) |

O guia de Markdown exige `README`, `CONTRIBUTING` e `AUTHORS` espelhados em português (`*.md`) e em inglês (`*.en.md`), com seletor de idioma, seções numeradas e rodapé de licença.

## 2. Regras Específicas de C

Onde este repositório é mais estrito que o guia de C, vale a regra abaixo.

| Regra | Especificação |
| :--- | :--- |
| Norma da linguagem | C23 (`-std=c23`, nunca `-std=gnu23`) em todos os arquivos `.c` e `.h` |
| Avisos | `-Wall -Wextra -Wpedantic -Werror`; nenhum aviso é aceito |
| Ambiente freestanding | Código bare-metal compilado com `-ffreestanding` depende apenas dos cabeçalhos garantidos pela norma e da libc do runtime |
| Nomenclatura | Identificadores em inglês com `snake_case`, constantes e macros em `UPPER_SNAKE_CASE`, tipos com sufixo `_t` |

A norma de referência é a [ISO/IEC 9899:2024](https://www.iso.org/standard/82075.html). Em trabalhos acadêmicos, cite-a com a entrada BibTeX abaixo:

```bibtex
@misc{iso9899,
  title        = {Information technology, Programming languages, C},
  author       = {{ISO/IEC}},
  year         = {2024},
  note         = {ISO/IEC 9899:2024 (C23)},
  howpublished = {\url{https://www.iso.org/standard/82075.html}}
}
```

## 3. Verificação Obrigatória Antes de Abrir Pull Request

Além dos comandos de cada guia, qualquer alteração em código, configuração ou documentação deve passar sem erros pelos comandos abaixo antes do envio:

```bash
uv run python tools/riscv_build/gen_profiles.py --profile rv32im --memory instr=int,data=int,icache=off,dcache=off --out build/target
riscv-tools --config build/target/config.yaml certify               # Executa a suíte ACT4 contra o núcleo em simulação
uv run riscv-tools --root . check-tree --kind certification        # Árvore do repositório
uv run python tools/riscv_build/act_docs.py check                   # Números de docs/*/act4/matrix.md
uv run python tools/riscv_build/act_inventory.py check              # Cobertura dos ELFs do ACT4 (dentro da imagem ci-act4)
```

O CI roda os jobs abaixo em todo Pull Request.

| Job | O que confere |
| :--- | :--- |
| `Repository: Tree` | A árvore do repositório, por `riscv-tools check-tree` |
| `Repository: Guides` | Os guias de Markdown e de Bash, por `riscv-tools --root . check-guides --lang markdown,bash` na imagem `ci-elf`, e os nomes antigos, por `riscv-tools --root . check-names` |
| `Repository: Version-Bump` | A versão do `pyproject.toml` e do `uv.lock` acima da `main` quando o PR muda algo além de documentação, submódulos e CI |
| `VHDL: Check` | As configurações de plataforma contra o Platform e o estilo do VHDL |
| `Certification: Plan` | Monta e imprime a matriz de pares do workflow automático, a partir dos `runs.json` do submódulo `Platform` |
| `Certification: ACT4 (<perfil> / <memória>)` | A certificação ACT4 de cada par de perfil e modelo de memória |
| `Certification: ACT4 (all)` | Passa quando os jobs acima passaram e todos os pares passaram ou foram reaproveitados |
| `CI: Reuse` | Calcula a chave de cada par e tira da matriz os que já passaram com a mesma chave |

A chave de um par é o resumo do submódulo `Platform`, de `tools/`, do `pyproject.toml`, do `uv.lock` e do workflow, e do digest da imagem `ci-act4`. Uma execução manual nunca reaproveita um passe. Cada job ACT4 tem limite de 360 minutos, porque os perfis completos rodam perto de 300 ELFs, um de cada vez.

Ao adicionar, renomear ou remover qualquer arquivo versionado, atualize imediatamente:
- `tools/riscv_build/certification.yaml`
- `README.md`, `README.en.md` e a documentação afetada

---

Copyright 2026 Insper. Licenciado sob a [Apache License, Version 2.0](LICENSE).
