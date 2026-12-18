# Certification

🌐 [Português](README.md) · [English](README.en.md)

Certification é o repositório que certifica o núcleo RISC-V do [Insper-RISC-V](https://github.com/insper-riscv/Insper-RISC-V) com a suíte oficial ACT4, em simulação.

A suíte [ACT4](https://github.com/riscv/riscv-arch-test) reúne os testes de arquitetura da RISC-V International. Cada teste roda no núcleo simulado (cocotb e GHDL) e termina aprovado ou reprovado.

## 1. O que há no repositório

### 1.1. O que é certificado

| Grupo | Itens |
| :--- | :--- |
| Bases | `I` (32 registradores) e `E` (16 registradores) |
| Extensões dos perfis de referência | `M`, `Zmmul`, `Zicsr`, `Zicntr`, `Zihpm`, `Zifencei`, `Zicclsm` |
| Extensões só dos perfis mínimos | `Zimop`, `Zicond`, `Zihintntl`, `Zihintpause` |

Um **perfil** é uma base mais um conjunto de extensões, como `rv32im_zicntr`. Um **modelo de memória** diz se as memórias de instruções e de dados ficam dentro ou fora do chip.

### 1.2. Pastas

| Pasta | Conteúdo |
| :--- | :--- |
| `tools/riscv_build/` | Geradores, configurações e alvos do ACT4 |
| `tools/riscv_build/act/sim/` | Topo VHDL simulado e testbenches cocotb |
| `tests/` | Testes dos geradores, sem simulação |
| `docs/` | Documentação em português e em inglês |
| [`Insper-RISC-V`](https://github.com/insper-riscv/Insper-RISC-V) | Submódulo com a plataforma (`Platform/`): o núcleo, as memórias e os periféricos |

### 1.3. Certificação no CI

| Workflow | Disparo | O que certifica |
| :--- | :--- | :--- |
| `certification.yml` | Pull Request, push na `main` e manual | Os perfis mínimos em todos os modelos de memória |
| `certification-profiles.yml` | Manual, com chave | Todos os perfis |
| `certification-profile.yml` | Manual | Um perfil em um modelo de memória |

## 2. Como certificar um perfil

Clone o repositório e abra um contêiner da imagem `ci-act4`, que já traz o compilador, o simulador e o ACT4.

```bash
git clone --recurse-submodules https://github.com/insper-riscv/Certification.git
cd Certification
docker run --rm -it -v "$PWD":/work -w /work ghcr.io/insper-riscv/ci-act4:latest bash
```

Dentro do contêiner, gere o alvo do perfil e rode a certificação.

```bash
uv sync
uv run python tools/riscv_build/gen_profiles.py --profile rv32i \
    --memory instr=int,data=int,icache=off,dcache=off --out build/target
riscv-tools --config build/target/config.yaml certify
```

A opção `--profile` escolhe o perfil e `--memory` escolhe o modelo. O resultado fica em `logs/certification/latest.log`.

Os testes dos geradores não precisam de simulação.

```bash
uv run pytest tests
```

## 3. Por onde começar

| Quero... | Leia |
| :--- | :--- |
| Saber o que é certificado | [Escopo e perfis](docs/pt-br/act4/scope.md) |
| Certificar outro perfil ou modelo de memória | [Matriz de certificação](docs/pt-br/act4/matrix.md) |
| Entender o hardware simulado | [Plataforma de simulação](docs/pt-br/act4/platform.md) |
| Contribuir com o repositório | [Guia de contribuição](CONTRIBUTING.md) |
| Ver todos os documentos | [Índice da documentação](docs/pt-br/README.md) |

---

Copyright 2026 Insper. Licenciado sob a [Apache License, Version 2.0](LICENSE).
