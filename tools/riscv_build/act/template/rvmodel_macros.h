// Macros do alvo ACT4 do Insper-RISC-V na plataforma modular. O núcleo busca na memória de instruções e lê e
// escreve na de dados; o linker põe cada seção onde ela roda e a simulação carrega as duas, então a partida não
// copia nada.

#ifndef _RVMODEL_MACROS_H
#define _RVMODEL_MACROS_H

// O stub da BOOT_MEMORY (link.ld põe .text.boot no endereço 0): o núcleo não executa a primeira palavra depois do
// reset, e o stub salta para a primeira instrução do teste, em 0x1000.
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

// gp e sp, que os testes esperam prontos. O `.option norelax` impede que o `la` do próprio gp vire um acesso
// relativo a gp.
#define RVMODEL_BOOT                                    \
  .option push                                          ;\
  .option norelax                                       ;\
1:auipc gp, %pcrel_hi(__global_pointer$)                 ;\
  addi  gp, gp, %pcrel_lo(1b)                            ;\
  .option pop                                           ;\
  la    sp, __stack_top

##### TERMINATION #####

// O tohost do HTIF: 1 aprova e 3 reprova.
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

// O console é uma palavra da memória de dados que o testbench observa e um anel de 2 KB que ele lê quando o teste
// reprova atrás das caches: a primeira palavra do anel é a próxima posição.
#define RVMODEL_IO_WRITE_STR(_R1, _R2, _R3, _STR_PTR) \
1:                           ;                        \
  lbu  _R1, 0(_STR_PTR)      ;                        \
  beqz _R1, 3f               ;                        \
  la   _R2, rv32_act_console ;                        \
  sb   _R1, 0(_R2)           ;                        \
  la   _R2, rv32_act_log     ;                        \
  lw   _R3, 0(_R2)           ;                        \
  andi _R3, _R3, 0x7FF       ;                        \
  add  _R2, _R2, _R3         ;                        \
  sb   _R1, 4(_R2)           ;                        \
  la   _R2, rv32_act_log     ;                        \
  addi _R3, _R3, 1           ;                        \
  sw   _R3, 0(_R2)           ;                        \
  addi _STR_PTR, _STR_PTR, 1 ;                        \
  j 1b                       ;                        \
3:

#endif
