"""As execuções da certificação: o que roda em cada camada, lido de `certification.yaml` e do Platform.

São três camadas, todas contra o Sail: os perfis da RISC-V (`RVI20U32`, `MC100-32` e `MC200-32`), os perfis mínimos
de cada extensão e os perfis completos `RV32I` e `RV32E`. A elas se somam as variantes do multiplicador, do divisor
e da largura do endereço. Os perfis da primeira e da terceira camada são plataformas de `Platform/src/test`, cujo
`runs.json` diz em que memórias cada uma roda; as demais usam a plataforma modular.
"""

import json
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from memory_models import MemoryModel, all_models, parse, problems

# A lista do que é certificado.
CERTIFICATION = "tools/riscv_build/certification.yaml"

# As plataformas de teste do submódulo Platform.
TEST_PLATFORMS = "Platform/src/test"

# A plataforma em que os perfis mínimos e as variantes rodam.
MODULAR = "modular"


@dataclass(frozen=True)
class Run:
    """Uma execução da certificação: um perfil num modelo de memória.

    Parameters
    ----------
    name : str
        Nome da execução, único junto com o modelo de memória.
    layer : str
        A camada: `profile`, `minimal`, `full` ou `variant`.
    model : MemoryModel
        O modelo de memória.
    platform : str
        Pasta da plataforma em `Platform/src/test`.
    extensions : tuple of str or None
        As extensões que substituem as do `platform.yaml` (`--profile`), ou `None` para as da plataforma.
    base : str
        A base (`i` ou `e`) das execuções da plataforma modular.
    core_profile : str
        O nome de perfil de `--profile` do `runs.json`, ou vazio.
    parameters : tuple of (str, str)
        Constantes do `config_pkg` que a execução troca.
    address_bits : int
        Largura do endereço físico; 32 usa o mapa da plataforma.
    """

    name: str
    layer: str
    model: MemoryModel
    platform: str = MODULAR
    extensions: tuple[str, ...] | None = None
    base: str = "i"
    core_profile: str = ""
    parameters: tuple[tuple[str, str], ...] = field(default=())
    address_bits: int = 32


def load(root: Path) -> dict[str, list[dict]]:
    """Lê o `certification.yaml`.

    Parameters
    ----------
    root : Path
        Raiz do repositório.

    Returns
    -------
    dict of {str: list of dict}
        As listas `profiles`, `minimal`, `full` e `variants`.
    """
    return yaml.safe_load((root / CERTIFICATION).read_text())


def _platform_runs(root: Path, layer: str, entry: dict) -> list[Run]:
    """Expande uma plataforma de `src/test` nas execuções do `runs.json` dela."""
    listed = json.loads((root / TEST_PLATFORMS / entry["platform"] / "runs.json").read_text())
    found = []
    for run in listed:
        profile = run.get("profile", "")
        model = parse(run["memory"])
        # A execução externa de um perfil completo é a que acrescenta o Zifencei.
        suffix = "_zifencei" if layer == "full" and "zifencei" in profile.split("_") else ""
        found.append(Run(entry["name"] + suffix, layer, model, platform=entry["platform"], core_profile=profile))
    return found


def _modular_runs(layer: str, entry: dict) -> list[Run]:
    """Expande um perfil da plataforma modular nos modelos de memória que o topo aceita."""
    extensions = tuple(entry.get("extensions", ()))
    models = [parse(text) for text in entry["memory"]] if "memory" in entry else all_models()
    parameters = tuple((key, str(value)) for key, value in entry.get("parameters", {}).items())
    return [
        Run(entry["name"], layer, model, extensions=extensions, base=entry.get("base", "i"),
            parameters=parameters, address_bits=entry.get("address_bits", 32))
        for model in models
        if not problems(model, set(extensions))
    ]


def all_runs(root: Path) -> list[Run]:
    """Lista todas as execuções da certificação, na ordem das camadas.

    Parameters
    ----------
    root : Path
        Raiz do repositório.

    Returns
    -------
    list of Run
        As execuções.
    """
    data = load(root)
    runs = [run for entry in data["profiles"] for run in _platform_runs(root, "profile", entry)]
    runs += [run for entry in data["minimal"] for run in _modular_runs("minimal", entry)]
    runs += [run for entry in data["full"] for run in _platform_runs(root, "full", entry)]
    runs += [run for entry in data["variants"] for run in _modular_runs("variant", entry)]
    return runs


def find_run(root: Path, name: str, model: MemoryModel) -> Run:
    """Acha a execução de um nome num modelo de memória.

    Parameters
    ----------
    root : Path
        Raiz do repositório.
    name : str
        Nome da execução.
    model : MemoryModel
        O modelo de memória.

    Returns
    -------
    Run
        A execução.

    Raises
    ------
    SystemExit
        Se não há execução com esse nome nesse modelo.
    """
    named = [run for run in all_runs(root) if run.name == name]
    if not named:
        raise SystemExit(f"no certification run named '{name}'")
    for run in named:
        if run.model == model:
            return run
    accepted = "\n  ".join(run.model.spec for run in named)
    raise SystemExit(f"{name} does not run on {model.spec}; it runs on:\n  {accepted}")
