-- =============================================================================
-- Topo de simulação do ACT4: a plataforma modular com os nomes de porta dos testbenches
--
-- Envolve o modular_sim_top do Platform e dá a ele as portas que os testbenches desta
-- pasta (test_act.py e test_act_sdram.py) observam. Com instr_on_bus e data_on_bus falsos é o
-- modelo integrated, e o testbench vê o barramento da memória de dados; com os dois verdadeiros é o
-- modelo external, em que as memórias de instruções e de dados ficam atrás das caches e o testbench
-- lê o tohost do chip de RAM pela porta de depuração. Os tamanhos são os da plataforma: as duas memórias
-- de 1 MB e caches de 4 kbit.
-- =============================================================================

library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

use work.config_pkg.addr_st;

entity act_modular_top is
  generic (
    -- Imagem da BOOT_MEMORY, uma palavra de 32 bits por linha em hexadecimal.
    boot_memory_file : string  := "default.hex";
    -- Imagem da memória de instruções, a partir do endereço 0.
    instr_file    : string  := "default.hex";
    -- Imagem da memória de dados, a partir da sua base.
    data_file     : string  := "";
    -- A memória de instruções fica fora do núcleo, alcançada pelo barramento.
    instr_on_bus        : boolean := false;
    -- A memória de dados fica fora do núcleo, alcançada pelo barramento.
    data_on_bus         : boolean := false;
    -- Bordas até a primeira palavra do chip de FLASH.
    instr_first_latency : natural := 24;
    -- Bordas entre as palavras seguintes da mesma linha do chip de FLASH.
    instr_next_latency  : natural := 4;
    -- Bordas entre o pedido e a conclusão de um acesso ao chip de RAM.
    data_ext_latency    : natural := 8
  );
  port (
    -- Clock do núcleo.
    i_clk            : in  std_logic;
    -- Clock do chip externo; a plataforma modular usa um só clock, então fica sem uso.
    i_clk_mem        : in  std_logic := '0';
    -- Reset, ativo em '1'.
    i_rst            : in  std_logic := '0';
    -- Índice da palavra do chip de RAM que a porta de depuração lê.
    i_dbg_word_addr  : in  std_logic_vector(23 downto 0) := (others => '0');
    -- Palavra do chip de RAM no índice de i_dbg_word_addr.
    o_dbg_word_data  : out std_logic_vector(31 downto 0);
    -- Acesso à memória de dados interna do núcleo.
    o_dmem_en       : out std_logic;
    -- Habilita a escrita na memória de dados.
    o_dmem_wren     : out std_logic;
    -- Endereço do acesso à memória de dados.
    o_dmem_addr     : out std_logic_vector(31 downto 0);
    -- Dado a escrever na memória de dados.
    o_dmem_wdata    : out std_logic_vector(31 downto 0);
    -- Habilitação de bytes da escrita na memória de dados.
    o_dmem_byteena  : out std_logic_vector(3 downto 0)
  );
end entity act_modular_top;

architecture structural of act_modular_top is
    -- Endereço do acesso à memória de dados, na largura ADDR_BITS do núcleo.
    signal dmem_addr : addr_st;
begin
  -- Os testbenches comparam o endereço em 32 bits, qualquer que seja o ADDR_BITS.
  o_dmem_addr <= std_logic_vector(resize(unsigned(dmem_addr), o_dmem_addr'length));

  u_top : entity work.modular_sim_top
    generic map (
      boot_memory_file       => boot_memory_file,
      instr_file         => instr_file,
      data_file          => data_file,
      instr_on_bus         => instr_on_bus,
      data_on_bus          => data_on_bus,
      instr_first_latency  => instr_first_latency,
      instr_next_latency   => instr_next_latency,
      data_ext_latency     => data_ext_latency
    )
    port map (
      i_clk           => i_clk,
      i_rst           => i_rst,
      i_dbg_word_addr => i_dbg_word_addr,
      o_dbg_word_data => o_dbg_word_data,
      o_dmem_en      => o_dmem_en,
      o_dmem_wren    => o_dmem_wren,
      o_dmem_addr    => dmem_addr,
      o_dmem_wdata   => o_dmem_wdata,
      o_dmem_byteena => o_dmem_byteena
    );
end architecture structural;
