"""Monta a matriz de (perfil, modelo de memória) que os workflows de teste ACT4 rodam e a imprime.

Uso, da raiz do repositório:

    uv run python tools/riscv_build/act_matrix.py minimal [--only REGEX]
    uv run python tools/riscv_build/act_matrix.py one --profile P --memory instr=ext,data=ext,icache=on,dcache=on

`minimal` e `all` listam todas as execuções de certification.yaml (as três camadas e as variantes); `one`, uma só.
Com `--github-output` o script grava `matrix=<JSON>` e `count=<n>` no arquivo de saídas do passo, e com
`--summary` acrescenta a tabela em Markdown ao resumo do job. Toda entrada vem por argumento (nunca interpolada em
shell) e é validada contra uma lista branca.
"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import memory_models
from act_runs import Run, all_runs, find_run

# Um nome de perfil só tem letras, algarismos e sublinhado; o filtro `--only` é uma expressão regular curta.
_NAME = re.compile(r"[A-Za-z0-9_]+")
_ONLY_MAX = 200


def matrix_entries(runs: list[Run], only: re.Pattern[str]) -> list[dict[str, str]]:
    """Escreve as execuções como as entradas da matriz do GitHub Actions.

    Parameters
    ----------
    runs : list of Run
        As execuções.
    only : re.Pattern
        Filtro sobre `<perfil>/<slug do modelo>`.

    Returns
    -------
    list of dict of {str: str}
        `profile`, `memory` e `slug` de cada execução que passa no filtro.
    """
    return [
        {"profile": run.name, "memory": run.model.spec, "slug": run.model.slug}
        for run in runs
        if only.search(f"{run.name}/{run.model.slug}")
    ]


def _markdown(run: list[dict[str, str]]) -> str:
    """Escreve a matriz como tabela Markdown, para o resumo do job.

    Parameters
    ----------
    run : list of dict of {str: str}
        Os pares que rodam.

    Returns
    -------
    str
        O texto Markdown.
    """
    counts: dict[str, list[str]] = {}
    for entry in run:
        counts.setdefault(entry["profile"], []).append(entry["slug"])
    lines = [f"### ACT4 matrix: {len(run)} jobs, {len(counts)} profiles", "", "| Profile | Jobs | Memory models |", "| :--- | ---: | :--- |"]
    lines += [f"| `{name}` | {len(slugs)} | {', '.join(f'`{s}`' for s in slugs)} |" for name, slugs in counts.items()]
    return "\n".join(lines) + "\n"


def main() -> None:
    """Lê os argumentos, monta a matriz, imprime e grava as saídas pedidas."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("mode", choices=("minimal", "all", "one"))
    parser.add_argument("--root", default=".", help="root of the repository")
    parser.add_argument("--profile", help="profile of the mode `one`")
    parser.add_argument("--memory", default="all", help="`all` or one model, in the --memory syntax")
    parser.add_argument("--only", default="", help="regular expression over <profile>/<memory slug>; empty keeps everything")
    parser.add_argument("--github-output", help="file of the step outputs of GitHub Actions")
    parser.add_argument("--summary", help="file of the job summary of GitHub Actions")
    args = parser.parse_args()

    if args.mode == "one" and not (args.profile and _NAME.fullmatch(args.profile)):
        parser.error("the mode `one` needs a valid --profile")
    if len(args.only) > _ONLY_MAX:
        parser.error("--only is too long")
    try:
        only = re.compile(args.only)
        model = None if args.memory == "all" else memory_models.parse(args.memory)
    except (re.error, ValueError) as error:
        parser.error(str(error))

    root = Path(args.root).resolve()
    if args.mode == "one":
        if model is None:
            parser.error("the mode `one` needs --memory")
        runs = [find_run(root, args.profile, model)]
    else:
        runs = [run for run in all_runs(root) if model is None or run.model == model]
    run = matrix_entries(runs, only)
    text = _markdown(run)
    print(text)
    if not run:
        sys.exit("no (profile, memory model) pair is left to run")
    if args.summary:
        with open(args.summary, "a", encoding="utf-8") as handle:
            handle.write(text)
    if args.github_output:
        with open(args.github_output, "a", encoding="utf-8") as handle:
            handle.write(f"matrix={json.dumps(run, separators=(',', ':'))}\ncount={len(run)}\n")


if __name__ == "__main__":
    main()
