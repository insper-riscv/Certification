/* Linker script dos alvos ACT4 na plataforma modular (Platform, src/test/modular).
 *
 *   0x00000000  BOOT_MEMORY, 4 KB   o stub que salta para a primeira instrução do teste (RVMODEL_DATA_SECTION)
 *   0x00001000  memória de instruções, 1 MB - 4 KB: o código do teste e das macros
 *   0x00100000  memória de dados, 1 MB: .rodata, .data, .bss e a pilha
 *   0x001FF000  os últimos 4 KB, fora da região ram: o anel do console (0x001FF000), tohost (0x001FFFE0),
 *               fromhost e o console
 *
 * Cada seção é carregada no endereço em que roda, então o mesmo ELF serve ao Sail (uma memória só) e ao núcleo,
 * cuja simulação carrega os primeiros 4 KB na BOOT_MEMORY e o resto nas duas memórias.
 */

MEMORY
{
  boot (rx) : ORIGIN = 0x00000000, LENGTH = 4K
  rom (rx)  : ORIGIN = 0x00001000, LENGTH = 1M - 4K
  ram (rw)  : ORIGIN = 0x00100000, LENGTH = 1M - 4K
}

TEST_BASE = ORIGIN(rom);
STACK_SIZE = 0x1000;
NUM_HARTS = 1;

OUTPUT_ARCH("riscv")
ENTRY(rvtest_entry_point)

PROVIDE(__stack_size = STACK_SIZE);
PROVIDE(__num_harts = NUM_HARTS);

SECTIONS
{
  .text.boot ORIGIN(boot) : { KEEP(*(.text.boot)) } > boot

  .text.init   TEST_BASE : { *(.text.init) } > rom
  .text.rvtest . : { *(.text.rvtest) *(.text.rvtest.*) } > rom
  .text.rvmodel . : { *(.text.rvmodel) *(.text.rvmodel.*) *(.text) *(.text.*) } > rom

  .rodata ORIGIN(ram) : { *(.rodata) *(.rodata.*) *(.srodata) *(.srodata.*) } > ram
  .data . : {
    . = ALIGN(4);
    /* gp reaches +/-0x800 around this point */
    PROVIDE(__global_pointer$ = . + 0x800);
    *(.data) *(.data.*) *(.sdata) *(.sdata.*)
  } > ram

  . = ALIGN(16);
  .bss (NOLOAD) : {
    __bss_start = .;
    *(.sbss) *(.sbss.*) *(.bss) *(.bss.*) *(COMMON)
    . = ALIGN(16);
    __bss_end = .;
  } > ram

  . = ALIGN(16);
  __stack_bottom = .;
  . += __stack_size * __num_harts;
  __stack_top = .;
  _end = .;

  ASSERT(__stack_top <= ORIGIN(ram) + LENGTH(ram), "the test does not fit in the data memory of the target")

  /* The HTIF words, from RVMODEL_DATA_SECTION, at the end of the data memory. No "> ram": a section
   * placed exactly at ORIGIN+LENGTH trips the region-overflow check of ld, though the address
   * is real memory. */
  .tohost 0x001FFFE0 (NOLOAD) : { *(.tohost) }
}

PROVIDE(rv32_act_console = 0x001FFFF0);
PROVIDE(rv32_act_log = 0x001FF000);
