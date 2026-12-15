# Matriz de certificação: perfis e modelos de memória

🌐 [Português](matrix.md) · [English](../../en/act4/matrix.md)

## 1. O que a matriz cruza

Cada job de certificação é um par (perfil, modelo de memória). O perfil é um conjunto de extensões do núcleo, como `rv32im_zicntr`. O modelo de memória diz onde ficam as memórias de instruções e de dados da plataforma modular de simulação e quais caches existem. O alvo ACT4 do par (UDB, configuração do Sail, `test_config.yaml`, linker e o config do `certify`) é gerado em tempo de execução e nunca é versionado; os 150 `config.profile-*.yaml`, `config.flash-*.yaml` e `config.flash-ram-*.yaml` versionados de `tools/riscv_build` continuam sendo o que os geradores escrevem, e o CI confere que a geração reproduz o que está commitado.

## 2. Os 16 modelos e os 4 que o topo aceita

A escolha tem quatro eixos, na sintaxe `--memory` do `riscv-tools`.

| Eixo | Valores |
| :--- | :--- |
| `instr` | `int` (dentro do chip) ou `ext` (chip de FLASH simulado) |
| `data` | `int` ou `ext` (chip de RAM simulado) |
| `icache` | `on` ou `off` |
| `dcache` | `on` ou `off` |

Eles dão $2^4 = 16$ combinações. O topo `modular_sim_top` do Insper-RISC-V instancia a cache de instruções apenas no ramo da memória de instruções externa e a de dados apenas no ramo da memória de dados externa, e não declara genéricos para as caches. Por isso a cache existe se, e somente se, a memória que ela serve é externa:

$$\text{icache} \iff \text{instr} = \text{ext}, \qquad \text{dcache} \iff \text{data} = \text{ext}$$

Sobram 4 combinações aceitas, as arquiteturas `A` (memórias de instruções e de dados internas), `B` (memória de instruções interna e de dados externa, com cache de dados), `C` (memória de instruções externa, com cache de instruções, e de dados interna) e `D` (as duas externas, com as duas caches); são os modelos `integrated`, `external-data`, `external-instruction` e `external` do topo. O GHDL confirma: ao elaborar `act_modular_top` com `INSTR_EXTERNAL` e `DATA_EXTERNAL` nos quatro valores, a elaboração chega à carga das imagens de memória; ao pedir `mem_l1i` ou `mem_l1d`, ela termina com `cannot find in top entity generic`.

| `rom` | `ram` | `icache` | `dcache` | Aceita | Motivo |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `int` | `int` | `off` | `off` | sim | Modelo integrado: as duas memórias respondem sem espera, e o testbench observa o barramento de escrita da memória de dados. |
| `int` | `ext` | `off` | `on` | sim | Dados externos: a cache de dados fica entre o núcleo e o chip de memória de dados, e o testbench lê o `tohost` do chip pela porta de depuração. |
| `ext` | `int` | `on` | `off` | sim | Instruções externas: a cache de instruções fica entre o núcleo e o chip de FLASH. |
| `ext` | `ext` | `on` | `on` | sim | Modelo externo: as duas caches, um roteador por cache e um árbitro para o chip de FLASH. |
| `int` | qualquer | `on` | qualquer | não | A cache de instruções não existe sobre uma memória de instruções interna. |
| qualquer | `int` | qualquer | `on` | não | A cache de dados não existe sobre uma memória de dados interna. |
| `ext` | qualquer | `off` | qualquer | não | O chip de FLASH fala o protocolo de linha da cache, e o `act_modular_top` não tem genérico para tirá-la. |
| qualquer | `ext` | qualquer | `off` | não | O chip de RAM fala o protocolo de linha da cache, e o `act_modular_top` não tem genérico para tirá-la. |

O comando de geração (seção 4) rejeita cada uma das 12 combinações recusadas e diz a razão. Uma cache sobre memória interna só adiciona latência e bloqueios, porque a memória já responde sem espera; essa combinação é válida para o `riscv-tools`, mas nenhum topo de simulação a monta.

### 2.1. Restrição do Zifencei

O teste `Zifencei-fence.i-00` reescreve o próprio código, então o corpo dele executa a partir da memória de dados. A busca de instruções só alcança essa memória pela cache de instruções, e a escrita só chega a ela pela cache de dados. Um perfil com Zifencei roda, portanto, apenas no modelo com as duas memórias externas e as duas caches. Nos outros três modelos o par é recusado.

## 3. Perfis mínimos

`tools/riscv_build/minimal_profiles.yaml` lista, para cada pasta de testes do ACT4 que o núcleo implementa, o menor perfil cujas extensões contêm o `REQUIRED_EXTENSIONS` dos testes da pasta, mais os perfis com tudo junto de cada base. As pastas vêm do checkout do ACT4 da imagem `ci-act4`, o mesmo commit das gems do UDB.

<!-- gen:table -->
| Perfil | Extensões acrescentadas à base | Pasta de testes | Testes | Jobs |
| :--- | :--- | :--- | ---: | ---: |
| `rv32i` | nenhuma | `rv32i/I` | 39 | 4 |
| `rv32im` | M | `rv32i/M` | 51 | 4 |
| `rv32i_zmmul` | Zmmul | `rv32i/Zmmul` | 43 | 4 |
| `rv32i_zicntr` | Zicntr | `rv32i/Zicntr` | 47 | 4 |
| `rv32i_zihpm` | Zihpm | `rv32i/Zihpm` | 47 | 4 |
| `rv32i_zicclsm` | Zicclsm | `rv32i/Zicclsm` | 44 | 4 |
| `rv32i_zifencei` | Zifencei | `rv32i/Zifencei` | 40 | 1 |
| `rv32i_zimop` | Zimop | `rv32i/Zimop` | 79 | 4 |
| `rv32i_zicond` | Zicond | `rv32i/Zicond` | 41 | 4 |
| `rv32i_zihintntl` | Zihintntl | `rv32i/Zihintntl` | 43 | 4 |
| `rv32i_zihintpause` | Zihintpause | `rv32i/Zihintpause` | 40 | 4 |
| `rv32e` | nenhuma | `rv32e/E` | 39 | 4 |
| `rv32em` | M | `rv32e/M` | 51 | 4 |
| `rv32e_zmmul` | Zmmul | `rv32e/Zmmul` | 43 | 4 |
| `rv32im_full` | M, Zicclsm, Zicntr, Zihpm, Zimop, Zicond, Zihintntl, Zihintpause | todas as pastas da base juntas | 113 | 4 |
| `rv32im_full_zifencei` | M, Zicclsm, Zicntr, Zihpm, Zifencei, Zimop, Zicond, Zihintntl, Zihintpause | todas as pastas da base juntas | 114 | 1 |
| `rv32em_full` | M, Zicclsm, Zicntr, Zihpm, Zimop, Zicond, Zihintntl, Zihintpause | todas as pastas da base juntas | 51 | 4 |
| `rv32em_full_zifencei` | M, Zicclsm, Zicntr, Zihpm, Zifencei, Zimop, Zicond, Zihintntl, Zihintpause | todas as pastas da base juntas | 51 | 1 |
<!-- /gen -->

Na base E rodam os testes que o ACT4 gera para RV32E (`tests/rv32e`), e na base I os que ele gera para RV32I (`tests/rv32i`). Um teste de uma base não é copiado para a outra, porque os de I podem usar os registradores `x16` a `x31`, que o E não tem. Por isso o `rv32em_full` roda os mesmos ELFs do `rv32em`, e as demais extensões que ele declara só têm teste na base I.

A contagem de testes é a dos ELFs que o ACT4 gera para o perfil, isto é, a dos arquivos cujo `REQUIRED_EXTENSIONS` o perfil cobre, incluindo os das extensões que ele implica. Os perfis `rv32i_zicntr` e `rv32i_zihpm` incluem o Zicsr porque os contadores são CSRs. O Zmmul tem perfil próprio porque é a variante de RTL que multiplica sem dividir. Zihintntl e Zihintpause não fazem parte da matriz de perfis do Core, e Zimop e Zicond fazem; o núcleo as liga por constantes do `config_pkg` (`ISA_ZIMOP`, `ISA_ZICOND`, `ISA_ZIHINTNTL`, `ISA_ZIHINTPAUSE`), e o gerador as aceita no conjunto de extensões do perfil.

<!-- gen:total -->
Os perfis `rv32i_zifencei`, `rv32im_full_zifencei` e `rv32em_full_zifencei` rodam em um só modelo cada (seção 2.1); os outros 15 rodam nos 4. O total do workflow automático é, portanto:

$$15 \times 4 + 3 \times 1 = 63 \text{ jobs}$$
<!-- /gen -->

## 4. Gerar o alvo em tempo de execução

```bash
uv run python tools/riscv_build/gen_profiles.py \
    --profile rv32i_zimop \
    --memory instr=ext,data=int,icache=on,dcache=off \
    --out build/target --jobs 4
riscv-tools --config build/target/config.yaml certify
```

| Opção | Efeito |
| :--- | :--- |
| `--profile` | Nome de um perfil da matriz do Core ou de `minimal_profiles.yaml`. |
| `--memory` | Modelo de memória, com as quatro chaves. Uma combinação que o topo não aceita, ou que o perfil não pode usar, termina o comando com a razão. |
| `--out` | Pasta que recebe `act/<alvo>/` e `config.yaml`. Dentro do repositório, ou em um caminho absoluto. |
| `--jobs` | Valor de `act.jobs`, que o `certify` repassa ao `make` do ACT4 como `JOBS=`. Zero deixa o ACT4 escolher. As simulações do `certify` rodam uma por vez. |

O alvo de um perfil (UDB, `sail.json`, `test_config.yaml` e linker) não depende do modelo de memória, porque o mapa é o mesmo nos quatro modelos. O que muda é o `config.yaml`.

| Modelo da memória de dados | Imagens | Testbench |
| :--- | :--- | :--- |
| `int` | Três imagens: BOOT_MEMORY, memória de instruções e memória de dados | `test_act.py`, que observa o barramento de escrita da memória de dados do núcleo |
| `ext` | Imagem das instruções e imagem dos dados (`flash_base` e `sdram_base`) | `test_act_sdram.py`, que lê o `tohost` do chip pela porta de depuração |

Os genéricos `INSTR_EXTERNAL` e `DATA_EXTERNAL` do `act_modular_top` acompanham o modelo. Um perfil com Zifencei ganha também o alvo `-ram`, com o corpo do teste na memória de dados, e o `config.yaml` o declara em `data_tests`. Os perfis de base RV32E precisam do overlay do UDB (`sh tools/riscv_build/install_udb_overlay.sh`) antes do `certify`.

`tools/riscv_build/act_matrix.py` monta e imprime a matriz dos workflows, com os pares deixados de fora e o motivo de cada um.

## 5. Workflows

| Workflow | Disparo | Cruza | Controles |
| :--- | :--- | :--- | :--- |
| `certification (ACT4)` | `pull_request`, `push` na `main` e manual | Os <!-- gen:profiles -->18<!-- /gen --> perfis mínimos com os modelos aceitos (<!-- gen:jobs -->63<!-- /gen --> jobs) | `max-parallel` de 4, `concurrency` por ramo, `act.jobs` de 4 |
| `certification (ACT4, all profiles and memory models)` | Manual, com chave | Todos os perfis (os 120 de referência da matriz do Core, sem Zimop e Zicond, e os mínimos) com os modelos aceitos | `confirmation` (valor do segredo `CERTIFICATION_RUN_SECRET`), `target`, `jobs`, `max-parallel`, `memory`, `only` |
| `certification (ACT4, one profile and memory model)` | Manual | Um perfil e um modelo | `profile`, `memory`, `target`, `jobs` |

A entrada `target` dos dois workflows manuais vale `simulated` (GHDL) ou `real` (a placa DE0-CV, em um runner self-hosted). O valor `real` termina o workflow com uma mensagem, porque o runner da placa não está configurado. Todas as entradas chegam ao shell por variáveis de ambiente e passam por uma lista branca de caracteres antes do uso, e a matriz é impressa no log e no resumo do job antes de qualquer simulação.

A matriz de todos os perfis, com `memory` em `all` e `only` vazio, passa do limite de 256 jobs de um run do GitHub (só os perfis de referência somam $60 \times 4 + 60 \times 1 = 300$ pares), e o job `Certification: Plan` a recusa. Reduza a matriz com `memory` ou `only`.

### 5.1. Onde os jobs rodam

O job `act4` dos workflows `certification (ACT4)` e `certification (ACT4, all profiles and memory models)` roda nos runners self-hosted com o rótulo `cert`, um por estação de trabalho, e cada runner executa um job por vez. Por isso o `max-parallel` é 4. O workflow de um só par roda em `ubuntu-26.04`. Os jobs `Certification: Plan`, `CI: Reuse`, `VHDL: Check`, `Certification: ACT4 (all)`, `Repository: Guides`, `Repository: Version-Bump` e `Repository: Tree` rodam em `ubuntu-26.04`, hospedados pelo GitHub.

| Condição | Runner do job `act4` |
| :--- | :--- |
| Variável da organização `RUNNERS_CERT` ausente ou diferente de `hosted` | `self-hosted` com o rótulo `cert` |
| `RUNNERS_CERT` igual a `hosted` | `ubuntu-26.04` |
| Pull request vindo de fork | `ubuntu-26.04`, sempre |

Para voltar ao runner hospedado em toda a organização, execute o comando abaixo; para voltar ao self-hosted, apague a variável com `gh variable delete RUNNERS_CERT --org insper-riscv`.

```bash
gh variable set RUNNERS_CERT --org insper-riscv --visibility all --body hosted
```

## 6. Dimensionamento

Cada job simula os testes do perfil um a um, e cada teste reanalisa o VHDL antes de simular.

| Perfil | Arquitetura | Testes | Tempo | RAM de pico | Estação |
| :--- | :--- | ---: | ---: | ---: | :--- |
| `rv32i_zicntr` | `A` | 47 | 488 s | 5,9 GiB | workstation3 |
| `rv32i_zicclsm` | `D` | 44 | 409 s | 3,0 GiB | workstation4 |
| `rv32i_zifencei` | `D` | 40 | 394 s | 3,0 GiB | workstation2 |
| `rv32im_full` | `B` | 113 | 894 s | 3,0 GiB | workstation2 |
| `rv32i_zimop` | `C` | 79 | 810 s | 5,9 GiB | workstation3 |
| `rv32e` | `C` | 39 | 440 s | 5,9 GiB | workstation4 |

A tabela traz pares rodados com `--jobs 6` em contêineres de 6 CPUs, cada um com a imagem `ci-act4`; todos os testes passaram. O tempo é de parede, e a RAM de pico é a do maior processo da simulação. Com a memória de dados interna (arquiteturas `A` e `C`) o pico é de 5,9 GiB, e com ela externa (`B` e `D`) de 3,0 GiB. Um teste leva de 8 a 10 s, quase todo na análise do VHDL.

Os <!-- gen:jobs -->63<!-- /gen --> jobs do workflow automático somam <!-- gen:runs -->3289<!-- /gen --> execuções de teste, cerca de <!-- gen:hours -->9<!-- /gen --> horas de simulação, sem contar o checkout recursivo, o `uv sync` e a geração dos ELFs. Com `max-parallel` de 4 a estimativa para a certificação é da ordem de <!-- gen:wall -->3<!-- /gen --> h, e o maior job leva cerca de 15 minutos de simulação (<!-- gen:largest -->`rv32im_full_zifencei`<!-- /gen -->, com <!-- gen:largest_tests -->114<!-- /gen --> testes). O testbench da RAM interna espera até 8 milhões de ciclos pelo `tohost`, porque a ROM externa atrás da cache de instruções multiplica a duração dos testes longos. Cada estação de trabalho tem 28 CPUs e 31 GB de RAM, o que comporta qualquer job.

---

Copyright 2026 Insper. Licenciado sob a [Apache License, Version 2.0](../../../LICENSE).
