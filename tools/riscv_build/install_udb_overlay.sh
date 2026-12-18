#!/bin/sh
# Instala no UDB do ACT4 a extensão E (RV32E), que o UDB publicado não declara, ao lado das extensões do pacote Python riscv-udb.
# O ACT4 abre o banco com Database.bundled() e não recebe diretório de overlay, então o arquivo entra na pasta de dados do
# pacote que o `uv run` do checkout do ACT4 usa (ext/E.yaml em _data/spec/std/isa).
# Uso, da raiz do repositório e antes do `certify` de um perfil rv32e*: sh tools/riscv_build/install_udb_overlay.sh
set -eu
overlay="$(pwd)/tools/riscv_build/act/udb-overlay/ext"
vendor_dir="${ACT_VENDOR_DIR:-/opt/riscv-foundation/act4/riscv-arch-test}"
package_dir=$(cd "$vendor_dir" && uv run --quiet python -c 'import pathlib, riscv_udb; print(pathlib.Path(riscv_udb.__file__).parent)')
target="$package_dir/_data/spec/std/isa/ext"
if [ ! -d "$target" ]; then
  echo "install_udb_overlay: $target not found" >&2
  exit 1
fi
cp -R "$overlay/." "$target/"
