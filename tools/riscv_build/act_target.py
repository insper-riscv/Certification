"""Gera, para uma execução da certificação, o alvo ACT4 e o config do `certify`.

Tudo parte do `config_pkg` que o `riscv-tools` escreve para a execução: o que o UDB declara e o que o Sail liga é o
que as constantes do pacote ligam no VHDL, então o alvo não tem uma segunda lista de extensões que possa divergir
do hardware. O que o RTL faz e o pacote não diz (o que o `mtval` recebe, os modos do `mtvec`) está escrito aqui.
"""

import json
import os
import re
import shutil
import subprocess
from dataclasses import dataclass, replace
from pathlib import Path

import yaml

from act_runs import MODULAR, TEST_PLATFORMS, Run

# O checkout do ACT4 (riscv-arch-test) da imagem `ci-act4`: os testes, as gems do UDB e o `make` são do mesmo
# commit, gravado em `<pai>/.tag`. A variável de ambiente `ACT4_DIR` troca o caminho; é o único lugar do
# repositório que o nomeia.
ACT4_DIR = Path(os.environ.get("ACT4_DIR", "/opt/riscv-foundation/act4/riscv-arch-test"))

# A matriz de perfis do Core, que dá os nomes que `--profile` aceita.
_MATRIX = "Platform/Core/profiles/matrix.yaml"

# Os modelos de linker, de macros e de Sail que todo alvo copia.
_TEMPLATE = "tools/riscv_build/act/template"

# Extensão: (constante do config_pkg, versão no UDB). A ordem é a da lista do UDB.
EXTENSIONS = {
    "M": ("ISA_M", "= 2.0"),
    "Zmmul": ("ISA_ZMMUL", "= 1.0.0"),
    "Zicsr": ("ISA_ZICSR", "= 2.0"),
    "Zicntr": ("ISA_ZICNTR", "= 2.0"),
    "Zihpm": ("ISA_ZIHPM", "= 2.0.0"),
    "Zifencei": ("ISA_ZIFENCEI", "= 2.0"),
    "Zicclsm": ("ISA_ZICCLSM", "= 1.0.0"),
    "Zimop": ("ISA_ZIMOP", "= 1.0.0"),
    "Zicond": ("ISA_ZICOND", "= 1.0"),
    "Zihintntl": ("ISA_ZIHINTNTL", "= 1.0.0"),
    "Zihintpause": ("ISA_ZIHINTPAUSE", "= 2.0.0"),
    "Zba": ("ISA_ZBA", "= 1.0.0"),
    "Zbb": ("ISA_ZBB", "= 1.0.0"),
    "Zbs": ("ISA_ZBS", "= 1.0.0"),
    "Zbc": ("ISA_ZBC", "= 1.0.0"),
    "Zbkb": ("ISA_ZBKB", "= 1.0.0"),
    "Zbkc": ("ISA_ZBKC", "= 1.0.0"),
    "Zbkx": ("ISA_ZBKX", "= 1.0.0"),
    "Zca": ("ISA_ZCA", "= 1.0.0"),
    "Zcb": ("ISA_ZCB", "= 1.0.0"),
    "Zcmp": ("ISA_ZCMP", "= 1.0.0"),
    "Zcmt": ("ISA_ZCMT", "= 1.0.0"),
    "Zcmop": ("ISA_ZCMOP", "= 1.0.0"),
    "Zilsd": ("ISA_ZILSD", "= 1.0"),
    "Zclsd": ("ISA_ZCLSD", "= 1.0"),
    "Ztso": ("ISA_ZTSO", "= 1.0.0"),
    "U": ("ISA_U", "= 1.0.0"),
    "Sscofpmf": ("ISA_SSCOFPMF", "= 1.0.0"),
    "Smepmp": ("ISA_SMEPMP", "= 1.0.0"),
    "Smrnmi": ("ISA_SMRNMI", "= 1.0.0"),
}

# As extensões sem pasta de testes no ACT4: o alvo as declara, mas nenhum teste é selecionado por elas.
_NO_FOLDER = frozenset({"Zcmp", "Zcmt", "Zilsd", "Zclsd", "Ztso", "U", "Sscofpmf", "Smepmp", "Smrnmi"})

# O teste que reescreve o próprio código roda da variante com o corpo na memória de dados.
_SELF_MODIFYING = "Zifencei-fence.i-00"

# O que o framework exige de um DUT com modo M: o CLINT da plataforma modular (0xE0000000). O topo de simulação
# não tem como levantar a interrupção externa e nenhuma pasta do ACT4 a pede; quem a pedir executa uma instrução
# ilegal, e o teste falha em vez de passar sem a interrupção.
_SM_MACROS = """
#define STANDARD_SM_SUPPORTED
#define RVMODEL_INTERRUPT_LATENCY 1
#define RVMODEL_TIMER_INT_SOON_DELAY 5000
"""

# Só com interrupções: a partida escreve nestes endereços, e sem o CLINT a escrita falharia antes de haver tratador.
_INTERRUPT_MACROS = """#define RVMODEL_MTIMECMP_ADDRESS 0xE0004000
#define RVMODEL_MTIME_ADDRESS 0xE000BFF8
#define RVMODEL_MSIP_ADDRESS 0xE0000000
#define RVMODEL_SET_MEXT_INT(_R1, _R2) .word 0;
#define RVMODEL_CLR_MEXT_INT(_R1, _R2)
"""

# O contador e o evento de referência do Sscofpmf: o desvio tomado (evento 3 do Core), que um `beq` sempre tomado
# produz. No Sail o mesmo seletor conta `fence`, que é o que o build de referência executa no lugar.
_SSCOFPMF_MACROS = """#define RVMODEL_HPM_COUNTER 3
#define RVMODEL_MHPMEVENT_VAL 3
#define RVMODEL_MHPMEVENT_CODE(_R1, _R2) .option push; .option norvc; beq x0, x0, .+4; .option pop;
"""

# Os índices dos contadores de eventos: o topo modular tem os 29 (`hpm_counters`), de 64 bits.
_HPM = range(3, 32)


@dataclass(frozen=True)
class Core:
    """O que o `config_pkg` de uma execução liga.

    Parameters
    ----------
    extensions : frozenset of str
        As extensões ligadas, com os nomes de `EXTENSIONS`.
    rve : bool
        Base E.
    interrupts : bool
        Interrupções de máquina.
    access_faults : bool
        Falhas de acesso fora do mapa.
    pmp : int
        Entradas do PMP.
    """

    extensions: frozenset[str]
    rve: bool
    interrupts: bool
    access_faults: bool
    pmp: int

    @property
    def csr(self) -> bool:
        """Diz se há CSRs.

        Returns
        -------
        bool
            O valor de `ISA_ZICSR`.
        """
        return "Zicsr" in self.extensions

    def act_extensions(self) -> list[str]:
        """Lista as pastas de testes que o `certify` pede ao ACT4.

        Returns
        -------
        list of str
            A base, as extensões com pasta e `PMP` quando há entradas.
        """
        listed = ["E" if self.rve else "I"]
        listed += [name for name in EXTENSIONS if name in self.extensions and name not in _NO_FOLDER]
        return listed + (["PMP"] if self.pmp else [])


def constant(package: str, name: str) -> str:
    """Lê o valor de uma constante do `config_pkg`, seguindo a cópia de outra constante.

    Parameters
    ----------
    package : str
        O texto do pacote.
    name : str
        Nome da constante.

    Returns
    -------
    str
        O valor, como escrito.

    Raises
    ------
    ValueError
        Se o pacote não declara a constante.
    """
    found = re.search(rf"constant\s+{name}\s*:\s*\w+\s*:=\s*(\w+)\s*;", package)
    if not found:
        raise ValueError(f"config_pkg without the constant {name}")
    value = found[1]
    if value.isupper() and re.search(rf"constant\s+{value}\s*:", package):
        return constant(package, value)
    return value


def set_constant(package: str, name: str, value: str) -> str:
    """Troca o valor de uma constante do `config_pkg`.

    As dependências entre as constantes ficam nos `assert` do próprio pacote, que falham na elaboração.

    Parameters
    ----------
    package : str
        O texto do pacote.
    name : str
        Nome da constante.
    value : str
        O valor novo, em VHDL.

    Returns
    -------
    str
        O texto com o valor trocado.

    Raises
    ------
    ValueError
        Se o pacote não declara a constante.
    """
    changed, count = re.subn(rf"(constant\s+{name}\s*:\s*\w+\s*:=\s*)[^;]+;", rf"\g<1>{value};", package)
    if not count:
        raise ValueError(f"config_pkg without the constant {name}")
    return changed


def read_core(package: str) -> Core:
    """Lê do `config_pkg` o que o núcleo da execução tem.

    Parameters
    ----------
    package : str
        O texto do pacote.

    Returns
    -------
    Core
        As extensões e os parâmetros.
    """
    on = frozenset(name for name, (key, _) in EXTENSIONS.items() if constant(package, key) == "true")
    return Core(
        extensions=on,
        rve=constant(package, "RVE") == "true",
        interrupts=constant(package, "PRIV_M_INTERRUPTS") == "true",
        access_faults=constant(package, "PRIV_ACCESS_FAULTS") == "true",
        pmp=int(constant(package, "PRIV_PMP_ENTRIES")),
    )


def profile_name(root: Path, base: str, extensions: tuple[str, ...]) -> str:
    """Dá o nome que o `--profile` aceita para uma base e um conjunto de extensões.

    A matriz do Core lista as extensões na ordem dos tokens do nome e, em `mutually_exclusive`, os pares
    (implicada, quem implica), em que a implicada não entra no nome. As extensões fora da matriz
    (`Zihintntl`, `Zihintpause`) são ligadas no `config_pkg`.

    Parameters
    ----------
    root : Path
        Raiz do repositório.
    base : str
        `i` ou `e`.
    extensions : tuple of str
        As extensões.

    Returns
    -------
    str
        O nome do perfil, como `rv32im_zicclsm_zicntr`.
    """
    matrix = yaml.safe_load((root / _MATRIX).read_text())
    hidden = {implied for implied, implier in matrix["mutually_exclusive"] if implier in extensions}
    chosen = [e for e in matrix["extensions"] if e["name"] in extensions and e["name"] not in hidden]
    letters = "".join(e["base_letter"] for e in chosen if "base_letter" in e)
    tokens = [e["name"].lower() for e in chosen if "base_letter" not in e]
    return "_".join([f"rv32{base}{letters}", *tokens])


def _riscv_tools(root: Path, *arguments: str) -> None:
    """Roda o `riscv-tools` na raiz pedida."""
    subprocess.run(["riscv-tools", *arguments], cwd=root, check=True)


def _narrow_platform(root: Path, out: Path, run: Run) -> Path:
    """Escreve a plataforma modular com um endereço mais estreito e gera o mapa dela.

    A memória de instruções e a de dados ficam onde estão, porque o programa do ACT4 usa os 2 MB. Fica só a UART,
    depois da memória de dados, sem CLINT, PLIC nem interrupções: o topo modular os acha pela base fixa da janela,
    acima de 0x80000000, e nenhum teste da variante os usa.

    Parameters
    ----------
    root : Path
        Raiz do repositório.
    out : Path
        Pasta que recebe `platform/`.
    run : Run
        A execução, com `address_bits` menor que 32.

    Returns
    -------
    Path
        A pasta da plataforma escrita.
    """
    source = root / TEST_PLATFORMS / MODULAR
    folder = out / "platform"
    folder.mkdir(parents=True, exist_ok=True)
    platform = yaml.safe_load((source / "platform.yaml").read_text())
    platform["address_bits"] = run.address_bits
    platform["profiles"] = os.path.relpath(root / _MATRIX, folder)
    for key in ("checks", "interrupts"):
        platform.pop(key, None)
    extensions = platform["core"]["extensions"]
    platform["core"]["extensions"] = [name for name in extensions if name != "Interrupts"] + ["AccessFaults"]
    platform["console"] = "jtag"
    platform["peripherals"] = {"UART": {"base": 0x200000, "size": "1K"}}
    platform["generate"] = {
        "vhdl": {**platform["generate"]["vhdl"], "path": "modular_map_pkg.vhd"},
        "config_pkg": {"path": "config_pkg.vhd"},
    }
    (folder / "platform.yaml").write_text(yaml.safe_dump(platform, sort_keys=False))
    return folder


def sim_inputs(root: Path, out: Path, run: Run) -> tuple[list[str], str]:
    """Pede ao `riscv-tools` as fontes e o `config_pkg` da execução.

    Parameters
    ----------
    root : Path
        Raiz do repositório.
    out : Path
        Pasta que recebe os arquivos intermediários.
    run : Run
        A execução.

    Returns
    -------
    tuple of (list of str, str)
        As fontes VHDL na ordem de análise, relativas à raiz, e o texto do `config_pkg`.
    """
    options = ["--memory", run.model.spec]
    if run.core_profile:
        options += ["--profile", run.core_profile]
    elif run.extensions is not None:
        options += ["--profile", profile_name(root, run.base, run.extensions)]
    synced = out / "config.platform.yaml"
    source = f"{TEST_PLATFORMS}/{run.platform}/config.yaml"
    _riscv_tools(root, *options, "platform", "sync", "--prefix", "Platform", "--source", source,
                 "--output", str(synced))
    data = yaml.safe_load(synced.read_text())["sim"]
    sources: list[str] = data["vhdl_sources"]
    package: str = data["config_pkg"]
    if run.address_bits != 32:
        folder = _narrow_platform(root, out, run)
        _riscv_tools(root, "--root", str(folder), *options, "generate-memory-map", "--platform", "platform.yaml")
        package = (folder / "config_pkg.vhd").read_text()
        narrow = relative(folder / "modular_map_pkg.vhd", root)
        sources = [narrow if s.endswith("/modular_map_pkg.vhd") else s for s in sources]
    if run.extensions is not None:
        # O config_pkg parte da plataforma modular: o que ela liga fora da matriz sai, o que a execução pede entra.
        for name in ("Zimop", "Zicond", "Zihintntl", "Zihintpause"):
            package = set_constant(package, EXTENSIONS[name][0], str(name in run.extensions).lower())
        if "Zicsr" not in read_core(package).extensions:
            package = set_constant(package, "PRIV_M_INTERRUPTS", "false")
    for key, value in run.parameters:
        package = set_constant(package, key, value)
    return sources, package


def relative(path: Path, root: Path) -> str:
    """Escreve o caminho a partir da raiz do repositório, ou o absoluto se ele está fora dela.

    Parameters
    ----------
    path : Path
        O caminho.
    root : Path
        A raiz do repositório.

    Returns
    -------
    str
        O caminho em formato POSIX.
    """
    try:
        return path.relative_to(root).as_posix()
    except ValueError:
        return path.as_posix()


def udb_config(name: str, core: Core) -> dict:
    """Descreve o núcleo no formato de configuração do UDB.

    Parameters
    ----------
    name : str
        Nome do alvo.
    core : Core
        O que o `config_pkg` liga.

    Returns
    -------
    dict
        A configuração.
    """
    base = {"name": "E", "version": "= 2.0.0"} if core.rve else {"name": "I", "version": "= 2.1"}
    listed = [base]
    # O UDB não descreve um núcleo sem Sm (precisa de MXLEN), e Sm exige Zicsr: os dois entram sempre. O que
    # roda é o que a lista de extensões do `certify` pede.
    listed += [
        {"name": extension, "version": version}
        for extension, (_, version) in EXTENSIONS.items()
        if extension in core.extensions or extension == "Zicsr"
    ]
    listed.append({"name": "Sm", "version": "= 1.12.0"})
    interrupts = core.interrupts
    params: dict[str, object] = {
        "MXLEN": 32,
        "PHYS_ADDR_WIDTH": 32,
        "MISA_CSR_IMPLEMENTED": True,
        "M_MODE_ENDIANNESS": "little",
        # Os traps: o que o trap_unit do Core faz com Zicsr.
        "TRAP_ON_ECALL_FROM_M": True,
        "TRAP_ON_EBREAK": True,
        "TRAP_ON_UNIMPLEMENTED_INSTRUCTION": core.csr,
        "TRAP_ON_RESERVED_INSTRUCTION": core.csr,
        "TRAP_ON_UNIMPLEMENTED_CSR": True,
        "TRAP_ON_ILLEGAL_WLRL": False,
        "PRECISE_SYNCHRONOUS_EXCEPTIONS": True,
        # mtval: o endereço nos desalinhados e nas falhas de acesso; zero no ebreak e na instrução ilegal.
        "REPORT_VA_IN_MTVAL_ON_BREAKPOINT": False,
        "REPORT_VA_IN_MTVAL_ON_LOAD_MISALIGNED": True,
        "REPORT_VA_IN_MTVAL_ON_STORE_AMO_MISALIGNED": True,
        "REPORT_VA_IN_MTVAL_ON_INSTRUCTION_MISALIGNED": True,
        # O UDB exige os três mesmo num núcleo que não gera falha de acesso.
        "REPORT_VA_IN_MTVAL_ON_LOAD_ACCESS_FAULT": True,
        "REPORT_VA_IN_MTVAL_ON_STORE_AMO_ACCESS_FAULT": True,
        "REPORT_VA_IN_MTVAL_ON_INSTRUCTION_ACCESS_FAULT": True,
        "REPORT_ENCODING_IN_MTVAL_ON_ILLEGAL_INSTRUCTION": False,
        "MTVAL_WIDTH": 32,
        "MISALIGNED_LDST": "Zicclsm" in core.extensions,
        "MISALIGNED_LDST_EXCEPTION_PRIORITY": "low",
        "MARCHID_IMPLEMENTED": False,
        "MIMPID_IMPLEMENTED": False,
        "CONFIG_PTR_ADDRESS": 0,
        "VENDOR_ID_BANK": 0,
        "VENDOR_ID_OFFSET": 0,
        "MTVEC_MODES": [0, 1] if interrupts else [0],
        "MTVEC_ACCESS": "rw",
        "MTVEC_ILLEGAL_WRITE_BEHAVIOR": "custom",
        "MTVEC_BASE_ALIGNMENT_DIRECT": 4,
        "PMA_GRANULARITY": 2,
        "NUM_PMP_ENTRIES": core.pmp,
        "MEI_INTR_IMPL": interrupts,
        "MSI_INTR_IMPL": interrupts,
        "MTI_INTR_IMPL": interrupts,
        "NON_STANDARD_EXTENSION_IMPLEMENTED": False,
        "WFI_FINITE": False,
        "WFI_U_MODE": False,
    }
    if interrupts:
        params["MTVEC_BASE_ALIGNMENT_VECTORED"] = 64
    if "M" in core.extensions:
        params["MUTABLE_MISA_M"] = False
    if "Zicclsm" in core.extensions:
        params["MISALIGNED_MAX_ATOMICITY_GRANULE_SIZE"] = 4
        params["MISALIGNED_SPLIT_STRATEGY"] = "sequential_bytes"
    if "Zicntr" in core.extensions:
        params["TIME_CSR_IMPLEMENTED"] = True
    if core.pmp:
        params |= {
            "PMP_GRANULARITY": 2,
            "NUM_USABLE_PMP_ENTRIES": core.pmp,
            "PMP_NA4_SUPPORTED": True,
            "PMP_NAPOT_SUPPORTED": True,
            "PMP_TOR_SUPPORTED": True,
        }
    if "U" in core.extensions:
        params |= {
            "MUTABLE_MISA_U": False,
            "U_MODE_ENDIANNESS": "little",
            "UXLEN": [32],
            "TRAP_ON_ECALL_FROM_U": True,
        }
    if "Zcmt" in core.extensions:
        # jvt: a base nos bits 31:6 e o modo zero.
        params |= {"JVT_BASE_TYPE": "mask", "JVT_BASE_MASK": 0xFFFFFFC0, "JVT_READ_ONLY": False}
    counters = "Zicntr" in core.extensions or "Zihpm" in core.extensions
    implemented = [
        (i in (0, 2) and "Zicntr" in core.extensions) or (i in _HPM and "Zihpm" in core.extensions) for i in range(32)
    ]
    params["MCOUNTINHIBIT_IMPLEMENTED"] = counters
    params["HPM_COUNTER_EN"] = [i in _HPM and "Zihpm" in core.extensions for i in range(32)]
    if counters:
        params["COUNTINHIBIT_EN"] = implemented
    params["MCOUNTENABLE_EN"] = [
        "U" in core.extensions and (implemented[i] or (i == 1 and "Zicntr" in core.extensions)) for i in range(32)
    ]
    if "Zihpm" in core.extensions:
        params |= {f"HPM_COUNTER{n}_WIDTH": 64 for n in _HPM}
        params["HPM_EVENTS"] = list(range(10))
    return {
        "$schema": "config_schema.json#",
        "kind": "architecture configuration",
        "type": "fully configured",
        "name": name,
        "description": f"Insper-RISC-V, {name}.",
        **({"arch_overlay": "rv32e"} if core.rve else {}),
        "implemented_extensions": listed,
        "params": params,
    }


def sail_config(template: dict, core: Core) -> dict:
    """Ajusta o modelo de configuração do Sail ao núcleo.

    Parameters
    ----------
    template : dict
        O `sail.json` do modelo, com o mapa de memória da plataforma.
    core : Core
        O que o `config_pkg` liga.

    Returns
    -------
    dict
        A configuração.
    """
    config = json.loads(json.dumps(template))
    base, extensions, memory = config["base"], config["extensions"], config["memory"]
    base["E"] = core.rve
    base["privileged_isa_version"] = "Privileged_ISA_1_12"
    for name in EXTENSIONS:
        # O Sail não modela Zcmp, Zcmt, Zilsd, Zclsd, Ztso, Smepmp nem Smrnmi: não há o que ligar.
        if name in ("Zcmp", "Zcmt", "Zilsd", "Zclsd", "Ztso", "Smepmp", "Smrnmi"):
            continue
        extensions.setdefault(name, {})["supported"] = name in core.extensions
    if "U" in core.extensions:
        extensions["U"]["mutable_misa"] = False
    zicntr, zihpm = "Zicntr" in core.extensions, "Zihpm" in core.extensions
    counters = (0x5 if zicntr else 0) | (0xFFFFFFF8 if zihpm else 0)
    mask = {"len": 32, "value": f"{counters:#x}"}
    base["mcountinhibit"] = {"supported": zicntr or zihpm, "writable_bits": mask}
    base["writable_hpm_counters"] = {"len": 32, "value": f"{0xFFFFFFF8 if zihpm else 0:#x}"}
    base["mcounteren_writable_bits"] = {"len": 32, "value": f"{counters | (0x2 if zicntr else 0):#x}"}
    if zihpm:
        base["hpmevent_width_bits"] = 4
    base["mtvec"] = {
        "direct": {"supported": True, "base_alignment": 2},
        "vectored": {"supported": core.interrupts, "base_alignment": 6 if core.interrupts else 2},
    }
    reported = ["load_address_misaligned", "samo_address_misaligned", "fetch_address_misaligned"]
    if core.access_faults or core.pmp:
        reported += ["load_access_fault", "samo_access_fault", "fetch_access_fault"]
    for cause in reported:
        base["xtval_nonzero"][cause] = True
    if "Sscofpmf" in core.extensions:
        config["platform"]["event_selectors"] = [{"event": "EV_FENCE", "selector": {"len": 64, "value": "0x3"}}]
    for source in config["platform"]["interrupts"]["machine"].values():
        source["supported"] = core.interrupts
    memory["pmp"].update({"grain": 0, "count": core.pmp, "usable_count": core.pmp})
    if "Zicclsm" in core.extensions:
        # A memória principal executa o acesso desalinhado; os periféricos ainda geram a exceção.
        memory["misaligned"]["exceptions"]["load_store"] = {"None": None}
        for region in memory["regions"]:
            if region["attributes"]["mem_type"] == "MainMemory":
                region["attributes"]["misaligned_exceptions"]["load_store"] = {"None": None}
    return config


def _macros(text: str, core: Core) -> str:
    """Ajusta as macros do modelo ao núcleo."""
    if core.csr:
        # Com os CSRs de máquina, o framework instala o tratador de trap e exige os endereços de interrupção.
        added = _SM_MACROS
        if core.interrupts:
            added += _INTERRUPT_MACROS
        if core.access_faults:
            # Um endereço fora do mapa do DUT e das regiões do Sail.
            added += "#define RVMODEL_ACCESS_FAULT_ADDRESS 0x40000000\n"
        if "Sscofpmf" in core.extensions:
            added += _SSCOFPMF_MACROS
        text = text.replace("#define _RVMODEL_MACROS_H\n", "#define _RVMODEL_MACROS_H\n" + added, 1)
    if "Smrnmi" not in core.extensions:
        return text
    # Com mnstatus.NMIE em zero, que é o reset, uma exceção vai ao vetor da NMI em vez do mtvec. Quem liga o bit é
    # a partida, no stub da BOOT_MEMORY, que só o núcleo executa (o Sail começa no teste e não modela o CSR).
    return text.replace("        nop;                                                 \\\n",
                        "        nop;                                                 \\\n"
                        "        .insn i 0x73, 6, x0, x8, 0x744;                      \\\n")


def write_target(root: Path, folder: Path, name: str, core: Core, linker: str = "link.ld") -> Path:
    """Escreve um alvo ACT4: UDB, `sail.json`, `test_config.yaml`, macros e linker.

    Parameters
    ----------
    root : Path
        Raiz do repositório.
    folder : Path
        Pasta do alvo; se existe, é apagada antes.
    name : str
        Nome do alvo.
    core : Core
        O que o `config_pkg` liga.
    linker : str
        O linker script do modelo que o alvo usa.

    Returns
    -------
    Path
        O `test_config.yaml`.
    """
    template = root / _TEMPLATE
    if folder.exists():
        shutil.rmtree(folder)
    folder.mkdir(parents=True)
    shutil.copyfile(template / linker, folder / "link.ld")
    (folder / "rvmodel_macros.h").write_text(_macros((template / "rvmodel_macros.h").read_text(), core))
    (folder / f"{name}.yaml").write_text(yaml.safe_dump(udb_config(name, core), sort_keys=False))
    sail = sail_config(json.loads((template / "sail.json").read_text()), core)
    (folder / "sail.json").write_text(json.dumps(sail, indent=2))
    (folder / "run_cmd.txt").write_text(f"sail_riscv_sim --config {relative(folder / 'sail.json', root)}\n")
    test_config = folder / "test_config.yaml"
    test_config.write_text(yaml.safe_dump({
        "name": name,
        "compiler_exe": "riscv32-unknown-elf-gcc",
        "objdump_exe": "riscv32-unknown-elf-objdump",
        "ref_model_exe": "sail_riscv_sim",
        "udb_config": f"{name}.yaml",
        "linker_script": "link.ld",
        "dut_include_dir": ".",
        "include_priv_tests": core.csr,
    }, sort_keys=False))
    return test_config


class _Literal(str):
    """Texto que o YAML escreve em bloco."""


yaml.SafeDumper.add_representer(
    _Literal, lambda dumper, text: dumper.represent_scalar("tag:yaml.org,2002:str", text, style="|"))


def write_run(root: Path, out: Path, run: Run, jobs: int | None) -> Path:
    """Gera, sem versionar, o alvo ACT4 de uma execução e o config do `certify`.

    Parameters
    ----------
    root : Path
        Raiz do repositório.
    out : Path
        Pasta que recebe `act/<alvo>/` e `config.yaml`.
    run : Run
        A execução.
    jobs : int or None
        Paralelismo do `make` do ACT4 (`act.jobs`); `None` é automático.

    Returns
    -------
    Path
        O `config.yaml` gerado, para o `riscv-tools --config`.
    """
    out.mkdir(parents=True, exist_ok=True)
    sources, package = sim_inputs(root, out, run)
    core = read_core(package)
    target = f"{run.name}__{run.model.slug}"
    test_config = write_target(root, out / "act" / target, target, core)
    folders = core.act_extensions()
    if not (run.model.instr_external and run.model.data_external):
        # Os testes de PMP saltam para código na memória de dados, que a busca só alcança com as duas externas.
        folders = [name for name in folders if name != "PMP"]
    act: dict[str, object] = {
        "vendor_dir": str(ACT4_DIR),
        "jobs": jobs or 0,
        "data_base": 0x100000,
        "boot_memory_bytes": 0x1000,
        "target_config": relative(test_config, root),
        "extensions": ",".join(folders),
    }
    if "Zifencei" in core.extensions and not core.rve:
        variant = write_target(root, out / "act" / f"{target}-ram", f"{target}-ram", core, "link-ram.ld")
        act["data_tests"] = [_SELF_MODIFYING]
        act["data_target_config"] = relative(variant, root)
        act["data_extensions"] = "Zifencei"
    images = {"BOOT_MEMORY_FILE": "{boot_hex_path}", "INSTR_FILE": "{hex_path}", "DATA_FILE": "{data_hex_path}"}
    if run.model.data_external:
        # O chip de RAM guarda a imagem dos dados, e o testbench lê o tohost dele.
        images = {"BOOT_MEMORY_FILE": "{hex_path}", "INSTR_FILE": "{hex_path}", "DATA_FILE": "{sdram_hex_path}"}
        act["flash_base"] = 0
        act["sdram_base"] = 0x100000
    config = {
        "toolchain": {"gcc": "riscv32-unknown-elf-gcc", "objcopy": "riscv32-unknown-elf-objcopy"},
        "isa": {"base": "e" if core.rve else "i", "default_ext": "", "canonical_order": "MAFDQLCBJTPVNH"},
        "memory": {"tohost_addr": 0x001FFFE0},
        "paths": {"build_dir": "build"},
        "sim": {
            "toplevel": "act_modular_top",
            "ghdl_std": "08",
            "vhdl_sources": [*sources, "tools/riscv_build/act/sim/act_modular_top.vhd"],
            "config_pkg": _Literal(package),
            "parameters": {
                **images,
                "INSTR_ON_BUS": str(run.model.instr_external).lower(),
                "DATA_ON_BUS": str(run.model.data_external).lower(),
            },
        },
        "act": act,
    }
    path = out / "config.yaml"
    path.write_text(
        f"# {run.name} em {run.model.spec}, gerado por gen_profiles.py; nada desta pasta é versionado.\n"
        + yaml.safe_dump(config, sort_keys=False, allow_unicode=True, width=1000))
    return path


# O mapa da placa DE0-CV: a FLASH de 252 KB a partir de 0x1000 e a SDRAM a partir de 0x40000000, de que o ACT4 usa
# 1 MB.
_BOARD_FLASH = (0x1000, 0x3F000)
_BOARD_SDRAM = (0x40000000, 0x100000)


def _board_region(region: dict, base: int, size: int) -> dict:
    """Devolve uma cópia da região de memória principal do Sail com outro endereço e tamanho."""
    copy = json.loads(json.dumps(region))
    copy["base"]["value"] = f"{base:#x}"
    copy["size"]["value"] = f"{size:#x}"
    return copy


def write_board_target(root: Path, folder: Path, name: str, core: Core, linker: str = "link.ld") -> Path:
    """Escreve o alvo ACT4 para o mapa da placa DE0-CV.

    É o alvo da plataforma modular com três trocas: o linker, que põe o código na FLASH (a partir de 0x1200,
    depois da página de cabeçalho da banca e do payload) e os dados na SDRAM em 0x40000000; as macros, que ao
    terminar saltam para a espera de reinício da BOOT_MEMORY; e as regiões de memória do Sail.

    Parameters
    ----------
    root, folder, name, core, linker
        Como em `write_target`.

    Returns
    -------
    Path
        O `test_config.yaml`.
    """
    test_config = write_target(root, folder, name, core)
    template = root / "tools/riscv_build/act/board-template"
    shutil.copyfile(template / linker, folder / "link.ld")
    (folder / "rvmodel_macros.h").write_text(_macros((template / "rvmodel_macros.h").read_text(), core))
    sail = json.loads((folder / "sail.json").read_text())
    main = next(r for r in sail["memory"]["regions"] if r["attributes"]["mem_type"] == "MainMemory")
    sdram = _board_region(main, *_BOARD_SDRAM)
    main["base"]["value"] = f"{_BOARD_FLASH[0]:#x}"
    main["size"]["value"] = f"{_BOARD_FLASH[1]:#x}"
    sail["memory"]["regions"].append(sdram)
    (folder / "sail.json").write_text(json.dumps(sail, indent=2))
    return test_config


def write_board(root: Path, out: Path, run: Run, jobs: int | None) -> Path:
    """Gera, sem versionar, o alvo ACT4 de um perfil para a placa DE0-CV e o config do `certify-board`.

    O config estende `config.platform-de0-cv.yaml`, que traz o mapa, o dispositivo JTAG e as portas de depuração,
    e acrescenta o lado do ACT4: o código vai para a FLASH pela banca A (cabeçalho, payload que salta para
    `flash_entry` e o código) e os dados para a SDRAM pela porta de depuração.

    Parameters
    ----------
    root, out, run, jobs
        Como em `write_run`; da execução valem as extensões e os parâmetros.

    Returns
    -------
    Path
        O `config.yaml` gerado, para o `riscv-tools --config`.
    """
    if run.extensions is None and not run.core_profile:
        raise SystemExit(f"{run.name} takes its core from Platform/src/test; the board needs a run with a --profile")
    out.mkdir(parents=True, exist_ok=True)
    _, package = sim_inputs(root, out, replace(run, platform="board/de0-cv"))
    core = read_core(package)
    target = f"{run.name}__board"
    test_config = write_board_target(root, out / "act" / target, target, core)
    act: dict[str, object] = {
        "vendor_dir": "vendor/riscv-arch-test",
        "jobs": jobs or 0,
        "target_config": relative(test_config, root),
        "extensions": ",".join(core.act_extensions()),
    }
    if "Zifencei" in core.extensions and not core.rve:
        variant = write_board_target(root, out / "act" / f"{target}-ram", f"{target}-ram", core, "link-ram.ld")
        act["data_tests"] = [_SELF_MODIFYING]
        act["data_target_config"] = relative(variant, root)
        act["data_extensions"] = "Zifencei"
    # A banca A (flash.banks da plataforma) começa com a página de cabeçalho e o payload que salta para a entrada;
    # um ELF maior que o armazenamento de FLASH da FPGA é relatado e não roda.
    act |= {
        "flash_base": 0x1000,
        "flash_bank": "A",
        "flash_entry": 0x1200,
        "flash_words": 65536,
        "sdram_base": 0x40000000,
        "sdram_region_bytes": 0x100000,
        "board_timeout_s": 30,
        "board_display": True,
    }
    base = root / "tools/riscv_build/config.platform-de0-cv.yaml"
    config = {"extends": Path(os.path.relpath(base, out)).as_posix(), "paths": {"build_dir": "build"}, "act": act}
    path = out / "config.yaml"
    path.write_text(
        f"# {run.name} na DE0-CV, gerado por gen_profiles.py --board; nada desta pasta é versionado.\n"
        + yaml.safe_dump(config, sort_keys=False, allow_unicode=True))
    return path
