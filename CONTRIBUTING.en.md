# Contribution Guide

🌐 [Português](CONTRIBUTING.md) · [English](CONTRIBUTING.en.md)

This document defines the contribution rules for the `Certification` repository. The per-language code rules and the common rules live in the organization guides; only the rules that belong to this repository stay here.

## 1. Organization Guides

The common rules (language, suppressions, secrets, and verification) are in the [guides README](https://github.com/insper-riscv/.github/blob/main/contributing/README.en.md). The guides of the languages this repository uses are:

| Language | Where it is used | Guide |
| :--- | :--- | :--- |
| Python | `tools/riscv_build/` and `tests/` | [python.md](https://github.com/insper-riscv/.github/blob/main/contributing/en/python.md) |
| VHDL | `tools/riscv_build/act/sim/act_modular_top.vhd` | [vhdl.md](https://github.com/insper-riscv/.github/blob/main/contributing/en/vhdl.md) |
| C | `rvmodel_macros.h` of the targets | [c.md](https://github.com/insper-riscv/.github/blob/main/contributing/en/c.md) |
| Bash | `tools/riscv_build/install_udb_overlay.sh` | [bash.md](https://github.com/insper-riscv/.github/blob/main/contributing/en/bash.md) |
| Markdown | Every `.md` | [markdown.md](https://github.com/insper-riscv/.github/blob/main/contributing/en/markdown.md) |

The Markdown guide requires `README`, `CONTRIBUTING`, and `AUTHORS` mirrored in Portuguese (`*.md`) and English (`*.en.md`), with a language switcher, numbered sections, and a license footer.

## 2. C-Specific Rules

Where this repository is stricter than the C guide, the rule below applies.

| Rule | Specification |
| :--- | :--- |
| Language standard | C23 (`-std=c23`, never `-std=gnu23`) across all `.c` and `.h` files |
| Warnings | `-Wall -Wextra -Wpedantic -Werror`; no warning is accepted |
| Freestanding environment | Bare-metal code compiled with `-ffreestanding` depends only on the headers the standard guarantees and on the runtime libc |
| Naming | Identifiers in English with `snake_case`, constants and macros in `UPPER_SNAKE_CASE`, types with the `_t` suffix |

The reference standard is [ISO/IEC 9899:2024](https://www.iso.org/standard/82075.html). In academic work, cite it with the BibTeX entry below:

```bibtex
@misc{iso9899,
  title        = {Information technology, Programming languages, C},
  author       = {{ISO/IEC}},
  year         = {2024},
  note         = {ISO/IEC 9899:2024 (C23)},
  howpublished = {\url{https://www.iso.org/standard/82075.html}}
}
```

## 3. Mandatory Verification Before Opening a Pull Request

Besides the commands of each guide, any change to code, configuration, or documentation must pass all commands below without errors before submission:

```bash
uv run python tools/riscv_build/gen_profiles.py --profile rv32im --memory instr=int,data=int,icache=off,dcache=off --out build/target
riscv-tools --config build/target/config.yaml certify               # Runs the ACT4 suite against the core in simulation
uv run riscv-tools --root . check-tree --kind certification        # Repository tree
uv run python tools/riscv_build/act_docs.py check                   # Numbers of docs/*/act4/matrix.md
uv run python tools/riscv_build/act_inventory.py check              # Coverage of the ACT4 ELFs (inside the ci-act4 image)
```

The CI runs the jobs below on every Pull Request.

| Job | What it checks |
| :--- | :--- |
| `Repository: Tree` | The repository tree, with `riscv-tools check-tree` |
| `Repository: Guides` | The Markdown and Bash guides, with `riscv-tools --root . check-guides --lang markdown,bash` in the `ci-elf` image, and old names, with `riscv-tools --root . check-names` |
| `Repository: Version-Bump` | The version of `pyproject.toml` and `uv.lock` above the one on `main` when the PR changes more than documentation, submodules and CI |
| `VHDL: Check` | The platform configurations against the Platform and the VHDL style |
| `Certification: Plan` | Builds and prints the matrix of pairs of the automatic workflow, from the `runs.json` files of the `Platform` submodule |
| `Certification: ACT4 (<profile> / <memory>)` | The ACT4 certification of each pair of profile and memory model |
| `Certification: ACT4 (all)` | Passes when the jobs above passed and every pair passed or was reused |
| `CI: Reuse` | Computes the key of each pair and takes out of the matrix the ones that already passed with the same key |

The key of a pair is the hash of the `Platform` submodule, of `tools/`, of `pyproject.toml`, of `uv.lock` and of the workflow, and of the digest of the `ci-act4` image. A manual run never reuses a pass. Each ACT4 job has a limit of 360 minutes, because the full profiles run close to 300 ELFs, one at a time.

When adding, renaming, or removing any versioned file, immediately update:
- `tools/riscv_build/certification.yaml`
- `README.md`, `README.en.md`, and the affected documentation

---

Copyright 2026 Insper. Licensed under the [Apache License, Version 2.0](LICENSE).
