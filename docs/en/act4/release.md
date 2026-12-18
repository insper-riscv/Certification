# Certification release

🌐 [Português](../../pt-br/act4/release.md) · [English](release.md)

## 1. What the release is

The release is the record of a certification that passed as a whole, published on GitHub with a title, a description and the logs attached. The ACT4 tests and the `riscv-udb` package come from the image `ghcr.io/insper-riscv/ci-act4:latest`, all of the same ACT4 commit, and that commit is in the description. The release is published by the person who ran the certification, with the steps of section 2; the workflows of this repository publish no releases.

## 2. How to assemble and publish

The commands run at the root of the repository, inside the `ci-act4` image.

1. For each (profile, memory model) pair, generate the target, certify and collect the result into its own subfolder of `results/`. RV32E base profiles need `sh tools/riscv_build/install_udb_overlay.sh` first.

```bash
uv run python tools/riscv_build/gen_profiles.py --profile rv32im \
    --memory instr=int,data=int,icache=off,dcache=off --out build/target
riscv-tools --config build/target/config.yaml certify
uv run python tools/riscv_build/act_result.py collect --profile rv32im \
    --memory instr=int,data=int,icache=off,dcache=off --out results/rv32im
```

2. Assemble the title, the description, the tag and the logs in `release/`, which must be empty or not exist. `--run-url` is the `https` address of the record of the run. `--kind profile` accepts a single result; with several pairs, use `--kind matrix`.

```bash
uv run python tools/riscv_build/release_notes.py --results results --out release \
    --mode manual --kind profile \
    --cert-commit "$(git rev-parse HEAD)" \
    --riscv-commit "$(git -C Insper-RISC-V rev-parse HEAD)" \
    --datetime "$(date -u +%Y-%m-%dT%H:%M:%SZ)" \
    --run-url https://github.com/insper-riscv/Certification
```

3. Publish the release.

```bash
mapfile -t logs < release/attachments.txt
gh release create "$(cat release/tag.txt)" "${logs[@]}" \
    --target "$(git rev-parse HEAD)" --title "$(cat release/title.txt)" \
    --notes-file release/notes.md --latest=false
```

## 3. Title and tag

| Options | Title of the release |
| :--- | :--- |
| `--mode auto` | The combination that was validated, for example `RV32 I/E M, Zmmul, Zicclsm, Zihintntl` |
| `--mode manual --kind matrix` | Date and time in UTC, `YYYY-MM-DD HH:MM UTC, matriz` |
| `--mode manual --kind profile` | Date and time in UTC, `YYYY-MM-DD HH:MM UTC, perfil <name>` |

The tag is unique, in the format `cert-YYYYMMDD-HHMMSS-<7 of the commit>`, because several certifications can have the same title. In the automatic title, the I or E base enters if at least one profile of it passed, and the modules enter in canonical order.

## 4. What the description holds

| Item | Content |
| :--- | :--- |
| Profiles | The collected profiles, with the base, the extensions, the number of memory models and of ELFs |
| ELFs per module | How many ELFs passed in each ACT4 test folder |
| Memory | For each pair, the instruction and data memories inside or outside the chip and the instruction and data caches |
| Versions | The ACT4 commit of the image, the Insper-RISC-V commit and the Certification commit |
| Run | The address given in `--run-url`, and the one of `--reused-from` when passed |

## 5. The attached logs

Each profile has a file `logs-<profile>.tar.gz` with the `latest.log`, the `test_list.md`, the `config.yaml` and the `result.json` of each memory model. Each attachment is under 2 GiB.

## 6. What blocks the release

`release_notes.py` ends with an error and writes nothing in any of these cases.

| Case | Condition |
| :--- | :--- |
| Failure | An ELF did not pass |
| No verdict | A job has no result per ELF |
| Repetition | The same pair appears twice |
| Incomplete matrix | With `--matrix`, a planned pair is missing or an extra one is present |
| Different versions | The jobs ran with different ACT4 commits |

## 7. Coverage

The two commands below check the minimal matrix before a complete certification. The first one, inside the `ci-act4` image, fails when the union of the ELFs of the minimal profiles differs from the set that ACT4 generates for the extensions of the core in the I and E bases. The second one fails when the numbers of the [certification matrix](matrix.md) differ from the computed ones.

```bash
uv run python tools/riscv_build/act_inventory.py check
uv run python tools/riscv_build/act_docs.py check
```

---

Copyright 2026 Insper. Licensed under the [Apache License, Version 2.0](../../../LICENSE).
