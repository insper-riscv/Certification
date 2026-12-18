# Release da certificação

🌐 [Português](release.md) · [English](../../en/act4/release.md)

## 1. O que é o release

O release é o registro de uma certificação que passou inteira, publicado no GitHub com título, descrição e os logs anexados. Os testes e o pacote `riscv-udb` do ACT4 vêm da imagem `ghcr.io/insper-riscv/ci-act4:latest`, todos do mesmo commit do ACT4, e esse commit vai na descrição. Quem publica o release é a pessoa que rodou a certificação, com os passos da seção 2; os workflows deste repositório não publicam releases.

## 2. Como montar e publicar

Os comandos rodam na raiz do repositório, dentro da imagem `ci-act4`.

1. Para cada par (perfil, modelo de memória), gere o alvo, certifique e recolha o resultado em uma subpasta própria de `results/`. Os perfis de base RV32E pedem antes o `sh tools/riscv_build/install_udb_overlay.sh`.

```bash
uv run python tools/riscv_build/gen_profiles.py --profile rv32im \
    --memory instr=int,data=int,icache=off,dcache=off --out build/target
riscv-tools --config build/target/config.yaml certify
uv run python tools/riscv_build/act_result.py collect --profile rv32im \
    --memory instr=int,data=int,icache=off,dcache=off --out results/rv32im
```

2. Monte o título, a descrição, a tag e os logs em `release/`, que precisa estar vazia ou não existir. O `--run-url` é o endereço `https` do registro da execução. O `--kind profile` aceita um só resultado; com vários pares, use `--kind matrix`.

```bash
uv run python tools/riscv_build/release_notes.py --results results --out release \
    --mode manual --kind profile \
    --cert-commit "$(git rev-parse HEAD)" \
    --riscv-commit "$(git -C Insper-RISC-V rev-parse HEAD)" \
    --datetime "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
    --run-url https://github.com/insper-riscv/Certification
```

3. Publique o release.

```bash
mapfile -t logs < release/attachments.txt
gh release create "$(cat release/tag.txt)" "${logs[@]}" \
    --target "$(git rev-parse HEAD)" --title "$(cat release/title.txt)" \
    --notes-file release/notes.md --latest=false
```

## 3. Título e tag

| Opções | Título do release |
| :--- | :--- |
| `--mode auto` | A combinação validada, por exemplo `RV32 I/E M, Zmmul, Zicclsm, Zihintntl` |
| `--mode manual --kind matrix` | Data e hora em UTC, `AAAA-MM-DD HH:MM UTC, matriz` |
| `--mode manual --kind profile` | Data e hora em UTC, `AAAA-MM-DD HH:MM UTC, perfil <nome>` |

A tag é única, no formato `cert-AAAAMMDD-HHMMSS-<7 do commit>`, porque várias certificações podem ter o mesmo título. No título automático, a base I ou E entra se ao menos um perfil dela passou, e os módulos entram na ordem canônica.

## 4. O que a descrição traz

| Item | Conteúdo |
| :--- | :--- |
| Perfis | Os perfis recolhidos, com a base, as extensões, a quantidade de modelos de memória e de ELFs |
| ELFs por módulo | Quantos ELFs passaram em cada pasta de testes do ACT4 |
| Memória | Para cada par, as memórias de instruções e de dados internas ou externas e as caches de instruções e de dados |
| Versões | O commit do ACT4 da imagem, o commit do Insper-RISC-V e o commit da Certification |
| Run | O endereço dado em `--run-url`, e o de `--reused-from` quando informado |

## 5. Os logs anexados

Cada perfil tem um arquivo `logs-<perfil>.tar.gz` com o `latest.log`, o `test_list.md`, o `config.yaml` e o `result.json` de cada modelo de memória. Cada anexo tem menos de 2 GiB.

## 6. O que impede o release

O `release_notes.py` termina com erro e não escreve nada em qualquer um destes casos.

| Caso | Condição |
| :--- | :--- |
| Falha | Algum ELF não passou |
| Sem veredito | Um job não tem resultado por ELF |
| Repetição | O mesmo par aparece duas vezes |
| Matriz incompleta | Com `--matrix`, falta um par planejado ou sobra um |
| Versões diferentes | Os jobs rodaram com commits diferentes do ACT4 |

## 7. Cobertura

Os dois comandos abaixo conferem a matriz mínima antes de uma certificação completa. O primeiro, dentro da imagem `ci-act4`, falha quando a união dos ELFs dos perfis mínimos difere do conjunto que o ACT4 gera para as extensões do núcleo nas bases I e E. O segundo falha quando os números da [matriz de certificação](matrix.md) diferem dos calculados.

```bash
uv run python tools/riscv_build/act_inventory.py check
uv run python tools/riscv_build/act_docs.py check
```

---

Copyright 2026 Insper. Licenciado sob a [Apache License, Version 2.0](../../../LICENSE).
