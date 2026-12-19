/* Linker script of the ACT4 target of the platform with the instruction memory behind the caches, for the tests
 * that rewrite their own code (the Zifencei tests): the body of the test sits in the data memory, where the
 * stores take effect, and only the entry code, the model macros and the constants sit in the instruction memory.
 *
 * The code and the constants of the test sit in the instruction memory, a FLASH chip at 0x00001000 (its first 0x200 bytes are the header page and the payload of the bank that the boot memory validates, written by the host) that the core reaches
 * through the instruction and the data cache; the data, the stack and the HTIF words sit in the data
 * memory, in the SDRAM at 0x40000000. The simulation and the board load the ELF as the host does: the
 * instruction memory image and the data memory image are written at the address each section runs from, and the boot memory only jumps to the
 * first instruction.
 *
 * The map is the one in sail.json (memory.regions) and in the testbench:
 *
 *   0x00001200  code of the test and of the model macros, then .rodata (instruction memory, read-only)
 *   0x40000000  .data, .bss and the stack, one after the other (data memory, in the SDRAM)
 *   0x400FFFE0  end of the data region proper; the last 32 bytes hold, outside the region of the
 *               linker (so the sections of the test never reach them):
 *                 0x400FFFE0  tohost     (8 bytes, HTIF)
 *                 0x400FFFE8  fromhost   (8 bytes, HTIF)
 *                 0x400FFFF0  console    (4 bytes, one character per store)
 */

MEMORY
{
  flash (rx)  : ORIGIN = 0x00001200, LENGTH = 252K - 0x200
  mem   (rwx) : ORIGIN = 0x40000000, LENGTH = 1M - 32
}

TEST_BASE = ORIGIN(flash);
STACK_SIZE = 0x1000;
NUM_HARTS = 1;

OUTPUT_ARCH("riscv")
ENTRY(rvtest_entry_point)

PROVIDE(__stack_size = STACK_SIZE);
PROVIDE(__num_harts = NUM_HARTS);

/* Explicit segments, without the ELF headers: a section aligned to 16 KB (the jump tests) would
 * otherwise start the first segment at the headers, at an address below the instruction memory. */
PHDRS
{
  code PT_LOAD FLAGS(5);
  data PT_LOAD FLAGS(6);
  htif PT_LOAD FLAGS(6);
}

SECTIONS
{
  .text.init   TEST_BASE : { *(.text.init) } > flash :code
  .text.rvmodel . : { *(.text.rvmodel) *(.text.rvmodel.*) } > flash
  .rodata . : { *(.rodata) *(.rodata.*) *(.srodata) *(.srodata.*) } > flash

  ASSERT(. <= ORIGIN(flash) + LENGTH(flash), "the test does not fit in the instruction memory of the target")

  .text.rvtest ORIGIN(mem) : { *(.text.rvtest) *(.text.rvtest.*) *(.text) *(.text.*) } > mem :data

  .data . : {
    . = ALIGN(4);
    /* gp reaches +/-0x800 around this point */
    PROVIDE(__global_pointer$ = . + 0x800);
    *(.data) *(.data.*) *(.sdata) *(.sdata.*)
  } > mem

  . = ALIGN(16);
  .bss (NOLOAD) : {
    __bss_start = .;
    *(.sbss) *(.sbss.*) *(.bss) *(.bss.*) *(COMMON)
    . = ALIGN(16);
    __bss_end = .;
  } > mem

  . = ALIGN(16);
  __stack_bottom = .;
  . += __stack_size * __num_harts;
  __stack_top = .;
  _end = .;

  ASSERT(. <= ORIGIN(mem) + LENGTH(mem), "the data of the test does not fit in the data memory region of the target")

  /* The HTIF words, from RVMODEL_DATA_SECTION, at the end of the data region. */
  .tohost ORIGIN(mem) + LENGTH(mem) (NOLOAD) : { *(.tohost) } :htif
}

PROVIDE(rv32_act_console = ORIGIN(mem) + LENGTH(mem) + 16);
