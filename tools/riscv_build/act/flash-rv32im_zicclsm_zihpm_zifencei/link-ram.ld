/* Linker script of the ACT4 target of the modular simulation platform for the tests that rewrite their own
 * code (the Zifencei tests): the body of the test sits in the data memory, where the stores take effect, and only
 * the entry code and the model macros sit in the instruction memory.
 *
 * Platform (Insper-RISC-V, src/simulation/modular).
 *
 * The map is the one of the platform: a 4 KB boot memory at the start, the instruction memory right after it up
 * to 1 MB, and 1 MB of data memory from 0x00100000. The core fetches the code of the test from the former and keeps
 * the data in the latter.
 * Every section is loaded at the address it runs from, so the same ELF is a valid program for the Sail model
 * (one flat memory that covers both regions) and for the core, whose simulation loads the first 4 KB into the
 * boot memory, the code region into the instruction memory and the data region into the data memory.
 *
 *   0x00000000  boot memory, 4 KB   the stub that jumps to the first instruction of the test (RVMODEL_DATA_SECTION)
 *   0x00001000  instruction memory, 1 MB - 4 KB: code of the test and of the model macros
 *   0x00100000  data memory, 1 MB: .rodata, .data, .bss, the stack
 *   0x001FFFE0  end of the data memory proper; the last 32 bytes hold, outside the ram region of the
 *               linker (so the sections of the test never reach them):
 *                 0x001FFFE0  tohost     (8 bytes, HTIF)
 *                 0x001FFFE8  fromhost   (8 bytes, HTIF)
 *                 0x001FFFF0  console    (4 bytes, one character per store)
 */

MEMORY
{
  boot (rx) : ORIGIN = 0x00000000, LENGTH = 4K
  rom (rx)  : ORIGIN = 0x00001000, LENGTH = 1M - 4K
  ram (rw)  : ORIGIN = 0x00100000, LENGTH = 1M - 32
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
  .text.rvmodel . : { *(.text.rvmodel) *(.text.rvmodel.*) } > rom
  ASSERT(. <= ORIGIN(rom) + LENGTH(rom), "the code of the test does not fit in the instruction memory of the target")

  .text.rvtest ORIGIN(ram) : { *(.text.rvtest) *(.text.rvtest.*) *(.text) *(.text.*) } > ram

  .rodata . : { *(.rodata) *(.rodata.*) *(.srodata) *(.srodata.*) } > ram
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

  ASSERT(__stack_top <= ORIGIN(ram) + LENGTH(ram), "the test does not fit in the data memory of the target")

  /* The HTIF words, from RVMODEL_DATA_SECTION, at the end of the data memory. No "> ram": a section
   * placed exactly at ORIGIN+LENGTH trips the region-overflow check of ld, though the address
   * is real memory. */
  .tohost ORIGIN(ram) + LENGTH(ram) (NOLOAD) : { *(.tohost) }
}

PROVIDE(rv32_act_console = ORIGIN(ram) + LENGTH(ram) + 16);
