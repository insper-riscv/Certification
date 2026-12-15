# rvmodel_macros.h
# DUT-specific macro definitions for rv32im_pipeline_core (RV32IM/src)
# under ACT4 — I/M only, no Zicsr, no trap/privilege support.
#
# See link.ld for why this differs from every other config's
# rvmodel_macros.h in this vendored framework: Harvard MODIFICADO
# (separate instruction/data buses, the instruction memory has no write path), so
# RVMODEL_BOOT below does the instruction-to-data memory copy + bss-zero + sp/gp setup
# this project's own crt0.S does for its regular tests — none of that
# is needed on the unified-memory targets (spike, cva6, ...) this
# macro file was originally modeled on.

#ifndef _RVMODEL_MACROS_H
#define _RVMODEL_MACROS_H

# tests/env/sail_macros.h unconditionally requires these two for every
# .sig.elf (signature-mode) build, regardless of ref_model_exe — a
# framework quirk confirmed by actually building against it:
# build_plan.py only auto-supplies them via sail.json when
# ref_model_type==SAIL (config.py), but riscv_arch_test.h includes
# sail_macros.h for EVERY .sig.elf build, Spike-referenced ones
# included. Since this project's own ref_model_exe is spike (see
# test_config.yaml), sail.json's own platform.clint/
# simple_interrupt_generator.base values (present here anyway, for if
# this ever switches to Sail) never actually reach the compiler —
# these values are pure placeholders to satisfy sail_macros.h's
# #ifndef guard, never used by anything that runs.
#define SAIL_CLINT_BASE_ADDRESS 0x2000000
#define SAIL_SIMPLE_INTERRUPT_GENERATOR_BASE_ADDRESS 0xC000000

# The data section also carries the code of the boot memory (link.ld puts .text.boot at address 0): the core
# does not execute the first word after the reset, then the stub jumps to the first instruction of the test
# at 0x1000. The simulation loads the first 4 KB of the ELF into the boot memory.
#define RVMODEL_DATA_SECTION \
        .pushsection .tohost,"aw",@progbits;                \
        .balign 8; .global tohost; tohost: .dword 0;         \
        .balign 8; .global fromhost; fromhost: .dword 0;     \
        .popsection;                                         \
        .pushsection .text.boot,"ax",@progbits;              \
        .option push;                                        \
        .option norvc;                                       \
        nop;                                                 \
        lui x1, 1;                                           \
        jalr x0, 0(x1);                                      \
        .option pop;                                         \
        .popsection

##### STARTUP #####

# RVMODEL_BOOT: the core has no CSRs and no privilege modes, so RVMODEL_BOOT_TO_MMODE stays
# undefined and RVMODEL_BOOT is the only boot-time hook. The simulation loads the data of the
# ELF straight into the data memory, so the boot only sets the registers a test relies on:
#   1. gp, with `.option norelax`: a `la` of a symbol within +/-0x800 of gp would otherwise be
#      relaxed into a gp-relative access while gp is still zero.
#   2. sp, at the top of the stack that the linker script reserves.
#define RVMODEL_BOOT                                    \
  .option push                                          ;\
  .option norelax                                       ;\
1:auipc gp, %pcrel_hi(__global_pointer$)                 ;\
  addi  gp, gp, %pcrel_lo(1b)                            ;\
  .option pop                                           ;\
  la    sp, __stack_top

// Left undefined on purpose, see the comment above.
//#define RVMODEL_BOOT_TO_MMODE

##### TERMINATION #####

# Same tohost HTIF encoding this project's OWN crt0.S already writes
# on every test's completion (rv32_wait_restart: "1 = pass, 3 = fail
# ((1 << 1) | 1)") — not a new convention, just reused here.
#define RVMODEL_HALT_PASS  \
  li x1, 1                ;\
  la t0, tohost           ;\
  write_tohost_pass:      ;\
    sw x1, 0(t0)          ;\
    sw x0, 4(t0)          ;\
  self_loop_pass:         ;\
    j self_loop_pass      ;\

#define RVMODEL_HALT_FAIL \
  li x1, 3                ;\
  la t0, tohost           ;\
  write_tohost_fail:      ;\
    sw x1, 0(t0)          ;\
    sw x0, 4(t0)          ;\
  self_loop_fail:         ;\
    j self_loop_fail      ;\

##### IO #####

# No initialization needed — the "console" is a single plain data
# memory word (rv32_act_console, see link.ld), watched directly off the
# ram_addr/ram_wdata bus by tools/riscv_build/act/sim/test_act.py,
# not a real UART with a status/ready register to poll.
//#define RVMODEL_IO_INIT(_R1, _R2, _R3)

#define RVMODEL_IO_WRITE_STR(_R1, _R2, _R3, _STR_PTR) \
1:                           ;                        \
  lbu  _R1, 0(_STR_PTR)      ; /* Load byte */        \
  beqz _R1, 3f               ; /* Exit if null */     \
2:                           ;                        \
  la   _R2, rv32_act_console ;                        \
  sb   _R1, 0(_R2)           ;                        \
  addi _STR_PTR, _STR_PTR, 1 ; /* Next char */        \
  j 1b                       ; /* Loop */              \
3:

#endif
