"""Gera o alvo ACT4 de uma execução da certificação e o config do `certify`; nada do que ele escreve é versionado.

Uso, da raiz do repositório:

    uv run python tools/riscv_build/gen_profiles.py --profile rv32i_zimop \
        --memory instr=int,data=ext,icache=off,dcache=on --out build/target [--jobs 4]
    riscv-tools --config build/target/config.yaml certify

O perfil é o nome de uma execução de tools/riscv_build/certification.yaml (com o sufixo `_zifencei` nos perfis
completos) e o modelo de memória é um dos que ela aceita. Com `--board` o alvo é o da DE0-CV, para o
`certify-board`, e o `--memory` só escolhe a execução.
"""
import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import memory_models
from act_runs import find_run
from act_target import write_board, write_run


def main() -> None:
    """Lê os argumentos, acha a execução e escreve o alvo dela."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("--root", default=".", help="root of the repository")
    parser.add_argument("--profile", required=True, help="name of the certification run")
    parser.add_argument("--memory", required=True, help="memory model (instr=int|ext,data=int|ext,icache=on|off,dcache=on|off)")
    parser.add_argument("--out", required=True, help="folder that receives the generated target and its config.yaml")
    parser.add_argument("--jobs", type=int, help="act.jobs of the generated config (JOBS= of the make of ACT4; 0 is automatic)")
    parser.add_argument("--board", action="store_true", help="generate the target for the DE0-CV board")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_]+", args.profile):
        parser.error(f"'{args.profile}' is not a profile name")
    if args.jobs is not None and not 0 <= args.jobs <= 256:
        parser.error("--jobs is between 0 and 256")
    try:
        model = memory_models.parse(args.memory)
    except ValueError as error:
        parser.error(str(error))
    root = Path(args.root).resolve()
    out = Path(args.out)
    out = out if out.is_absolute() else root / out
    write = write_board if args.board else write_run
    print(write(root, out.resolve(), find_run(root, args.profile, model), args.jobs))


if __name__ == "__main__":
    main()
