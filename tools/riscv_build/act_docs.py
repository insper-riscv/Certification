"""Escreve e confere os trechos gerados de `docs/<idioma>/act4/matrix.md` a partir de `certification.yaml`.

Uso, da raiz do repositório:

    uv run python tools/riscv_build/act_docs.py write    # reescreve os trechos gerados dos dois idiomas
    uv run python tools/riscv_build/act_docs.py check    # falha se algum trecho difere do que `write` escreveria

Os trechos gerados ficam entre `<!-- gen:NOME -->` e `<!-- /gen -->` (a tabela dos perfis de cada camada e o total
de jobs). O resto do texto é escrito à mão.
"""

import argparse
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from act_runs import all_runs

# Um trecho gerado: o nome, e o texto antigo entre os marcadores.
_GEN = re.compile(r"<!-- gen:(\w+) -->(.*?)<!-- /gen -->", re.DOTALL)

_HEADERS = {
    "pt-br": "| Perfil | Extensões ou plataforma | Jobs |",
    "en": "| Profile | Extensions or platform | Jobs |",
}


def _table(root: Path, lang: str, layer: str) -> str:
    """Escreve a tabela dos perfis de uma camada.

    Parameters
    ----------
    root : Path
        Raiz do repositório.
    lang : str
        `pt-br` ou `en`.
    layer : str
        `profile`, `minimal`, `full` ou `variant`.

    Returns
    -------
    str
        A tabela em Markdown, com uma linha por perfil.
    """
    runs = [run for run in all_runs(root) if run.layer == layer]
    jobs = Counter(run.name for run in runs)
    lines = [_HEADERS[lang], "| :--- | :--- | ---: |"]
    for run in {run.name: run for run in runs}.values():
        if run.extensions is None:
            what = f"`src/test/{run.platform}`"
        else:
            what = ", ".join([f"RV32{run.base.upper()}", *run.extensions])
            what += "".join(f", `{key}={value}`" for key, value in run.parameters)
            what += f", `ADDR_BITS={run.address_bits}`" if run.address_bits != 32 else ""
        lines.append(f"| `{run.name}` | {what} | {jobs[run.name]} |")
    return "\n".join(lines)


def render(root: Path, lang: str, current: str) -> str:
    """Troca o conteúdo de cada trecho gerado do texto pelo valor calculado.

    Parameters
    ----------
    root : Path
        Raiz do repositório.
    lang : str
        `pt-br` ou `en`.
    current : str
        O texto atual de `matrix.md`.

    Returns
    -------
    str
        O texto com os trechos gerados atualizados.

    Raises
    ------
    KeyError
        Se o texto cita um trecho que o gerador não conhece.
    """
    values = {layer: "\n" + _table(root, lang, layer) + "\n" for layer in ("profile", "minimal", "full", "variant")}
    values["jobs"] = str(len(all_runs(root)))
    return _GEN.sub(lambda found: f"<!-- gen:{found.group(1)} -->{values[found.group(1)]}<!-- /gen -->", current)


def doc_path(root: Path, lang: str) -> Path:
    """Dá o caminho do `matrix.md` de um idioma."""
    return root / "docs" / lang / "act4" / "matrix.md"


def main() -> None:
    """Lê o comando e escreve ou confere os dois idiomas."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").split("\n")[0])
    parser.add_argument("mode", choices=("write", "check"))
    parser.add_argument("--root", default=".", help="root of the repository")
    args = parser.parse_args()
    root = Path(args.root).resolve()
    stale = []
    for lang in _HEADERS:
        path = doc_path(root, lang)
        current = path.read_text(encoding="utf-8")
        wanted = render(root, lang, current)
        if wanted != current:
            stale.append(str(path.relative_to(root)))
            if args.mode == "write":
                path.write_text(wanted, encoding="utf-8")
    if stale and args.mode == "check":
        sys.exit("these files differ from certification.yaml; run `uv run python tools/riscv_build/act_docs.py write`:\n  " + "\n  ".join(stale))
    print("rewritten: " + ", ".join(stale) if stale else "up to date")


if __name__ == "__main__":
    main()
