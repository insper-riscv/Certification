"""Testes da geração do alvo ACT4 a partir do `config_pkg`, sem o `riscv-tools` da imagem."""

import json
import shutil
from pathlib import Path

import pytest
import yaml

import act_target
import memory_models
from act_runs import Run

ROOT = Path(__file__).resolve().parent.parent

_INTERNAL = "instr=int,data=int,icache=off,dcache=off"
_EXTERNAL = "instr=ext,data=ext,icache=on,dcache=on"


def package(on: tuple[str, ...] = (), rve: bool = False, pmp: int = 0) -> str:
    """Escreve um `config_pkg` mínimo com as extensões pedidas ligadas."""
    lines = [f"constant RVE : boolean := {str(rve).lower()};", f"constant PRIV_PMP_ENTRIES : natural := {pmp};"]
    lines += ["constant PRIV_M_INTERRUPTS : boolean := false;", "constant PRIV_ACCESS_FAULTS : boolean := false;"]
    lines += [f"constant {key} : boolean := {str(name in on).lower()};" for name, (key, _) in act_target.EXTENSIONS.items()]
    return "\n".join(lines) + "\n"


def generate(monkeypatch: pytest.MonkeyPatch, tmp_path: Path, text: str, spec: str) -> dict:
    """Gera uma execução com o `config_pkg` dado e devolve o config."""
    root = tmp_path / "root"
    shutil.copytree(ROOT / "tools/riscv_build/act/template", root / "tools/riscv_build/act/template")
    monkeypatch.setattr(act_target, "sim_inputs", lambda *_: (["a.vhd"], text))
    run = Run("p", "minimal", memory_models.parse(spec), extensions=())
    return yaml.safe_load(act_target.write_run(root, root / "build", run, 4).read_text())


def test_constants_follow_a_copy_and_missing_ones_are_errors() -> None:
    """Uma constante que copia outra vale o valor da copiada, e uma ausente é erro."""
    text = "constant M_SOURCE : boolean := true;\nconstant ISA_M : boolean := M_SOURCE;\n"
    assert act_target.constant(text, "ISA_M") == "true"
    assert "M_SOURCE : boolean := false;" in act_target.set_constant(text, "M_SOURCE", "false")
    with pytest.raises(ValueError, match="without the constant"):
        act_target.set_constant(text, "ISA_A", "true")


def test_external_memories_and_zifencei(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Com as memórias externas o config traz as imagens e a variante do teste que reescreve o código."""
    config = generate(monkeypatch, tmp_path, package(("Zifencei",)), _EXTERNAL)
    assert config["sim"]["parameters"]["DATA_ON_BUS"] == "true"
    assert config["act"]["sdram_base"] == 0x100000
    assert config["act"]["data_tests"] == ["Zifencei-fence.i-00"]
    assert (tmp_path / "root" / config["act"]["data_target_config"]).is_file()


def test_internal_memories_have_no_external_images(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Sem memória externa, o config não aponta imagem de chip nem variante."""
    act = generate(monkeypatch, tmp_path, package(), _INTERNAL)["act"]
    assert act["extensions"] == "I"
    assert "sdram_base" not in act and "data_tests" not in act


def test_machine_mode_and_pmp(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Com CSRs o alvo instala o tratador de trap; com PMP a pasta de testes entra e o Sail recebe as entradas."""
    config = generate(monkeypatch, tmp_path, package(("Zicsr", "Zcmp"), pmp=16), _EXTERNAL)
    assert config["act"]["extensions"] == "I,Zicsr,PMP"
    target = (tmp_path / "root" / config["act"]["target_config"]).parent
    assert "#define STANDARD_SM_SUPPORTED" in (target / "rvmodel_macros.h").read_text()
    assert json.loads((target / "sail.json").read_text())["memory"]["pmp"]["count"] == 16


def test_pmp_tests_need_both_memories_external(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Com uma memória interna a busca não alcança os dados, e a pasta PMP não é pedida."""
    assert generate(monkeypatch, tmp_path, package(("Zicsr",), pmp=16), _INTERNAL)["act"]["extensions"] == "I,Zicsr"


def test_machine_mode_without_interrupts_writes_no_clint(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """Sem interrupções as macros não dão endereços de CLINT, em que a partida escreveria."""
    config = generate(monkeypatch, tmp_path, package(("Zicsr",)), _EXTERNAL)
    macros = (tmp_path / "root" / config["act"]["target_config"]).parent / "rvmodel_macros.h"
    assert "MTIMECMP" not in macros.read_text()


def test_smrnmi_sets_nmie_in_the_boot_stub(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """O stub que só o núcleo executa liga mnstatus.NMIE."""
    config = generate(monkeypatch, tmp_path, package(("Zicsr", "Smrnmi")), _EXTERNAL)
    macros = (tmp_path / "root" / config["act"]["target_config"]).parent / "rvmodel_macros.h"
    assert "0x744" in macros.read_text()


def test_board_target_maps_flash_and_sdram(tmp_path: Path) -> None:
    """O alvo da placa põe as instruções em 0x1000 e os dados em 0x40000000 no Sail."""
    core = act_target.read_core(package(("M",)))
    test_config = act_target.write_board_target(ROOT, tmp_path / "t", "t", core)
    regions = json.loads((test_config.parent / "sail.json").read_text())["memory"]["regions"]
    main = [r for r in regions if r["attributes"]["mem_type"] == "MainMemory"]
    assert [r["base"]["value"] for r in main] == ["0x1000", "0x40000000"]


@pytest.mark.parametrize(
    ("base", "extensions", "expected"),
    [
        ("i", (), "rv32i"),
        ("i", ("M", "Zicsr", "Zicntr"), "rv32im_zicntr"),
        ("e", ("Zca", "Zcb", "Zbb", "Zmmul"), "rv32e_zmmul_zbb_zcb"),
        ("i", ("Zihintntl", "Zca"), "rv32i_zca"),
    ],
)
def test_profile_name_follows_the_matrix_of_the_core(base: str, extensions: tuple[str, ...], expected: str) -> None:
    """O nome segue a ordem da matriz, omite a extensão implicada e deixa de fora o que ela não tem."""
    assert act_target.profile_name(ROOT, base, extensions) == expected
