# Firmware

## Estado da Rev A

O repositório contém dois níveis:

- `coupler_core`: conversão dos detectores, SWR, limites de segurança, protocolo,
  mapeamento de relés e busca coarse/refine; testado nativamente;
- `antenna_coupler.uf2`: imagem de bring-up para Pico H que inicializa o
  hardware, grava a palavra de bypass, mantém `OE_N` em estado seguro e alimenta
  o watchdog.

A variante STM32F405RG adiciona `firmware/pyboard`, uma imagem MicroPython de
bring-up com a mesma palavra zero e leitura diagnóstica do MMA7660. Ela não é uma
porta de campo; o plano para reutilizar o núcleo C++ está em
`STM32F405RG/firmware-port.md`.

Por decisão de segurança, a imagem Rev A ainda **não executa sintonia autônoma,
não aciona PTT, não lê o ADS1115 e não grava memória**. Esses recursos só devem
ser integrados depois de TP-DC e TP-RF-01 a TP-RF-05 em hardware real. O núcleo
algorítmico não equivale a firmware de campo qualificado.

## Compilação

```bash
./tools/build-firmware.sh
```

O wrapper usa por padrão Pico SDK 2.3.0 e Arm GNU Toolchain 15.2.Rel1 instalados
fora do repositório. Saídas:

- `build/pico/antenna_coupler.elf`
- `build/pico/antenna_coupler.bin`
- `build/pico/antenna_coupler.hex`
- `build/pico/antenna_coupler.uf2`

Testes no computador:

```bash
cmake -S firmware -B build/host -G Ninja -DCOUPLER_BUILD_PICO=OFF
cmake --build build/host
ctest --test-dir build/host --output-on-failure
```

## Mapeamento lógico

Os bits Q0–Q6 selecionam L1–L7; Q7 escolhe o lado do banco C; Q8–Q14 selecionam
C1–C7; Q15 energiza K0 e ativa a rede. Palavra zero significa bypass. Os bits
são deslocados LSB primeiro e só chegam às saídas no pulso de `RCLK`.

`apply_relays()` desabilita as saídas, desloca, trava, aguarda e reabilita. Isso
não autoriza hot-switching: a integração final precisa confirmar RF abaixo do
limite e PTT inibido antes de chamar a função.

## Protocolo previsto

USB CDC aceita linhas ASCII terminadas em LF:

```text
STATUS?
TUNE
BYPASS
ABORT
HELP
```

O parser e a resposta JSON versão 1 têm testes unitários. O loop USB da imagem de
campo ainda está pendente.

## Gravação

Com o Pico desconectado da placa de potência, mantenha BOOTSEL pressionado,
conecte USB e copie o UF2 para `RPI-RP2`. Depois de reiniciar confirme, com
multímetro, `OE_N` alto durante reset e todos os relés liberados. Não grave uma
imagem nova com transmissor conectado.
