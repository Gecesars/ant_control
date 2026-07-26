# Arquitetura

## Visão de blocos

```text
 RADIO ── ponte FWD/REV ── relé bypass fail-safe ── banco L ── ANTENNA
   │            │                                  │             │
   │            │                                  └── banco C ──┴─ chassi RF
   │                                         lado TX/ANT selecionável
   │
   ├── amostra de frequência ── comparador ── controlador Pico/Pyboard
   └── AD8307 FWD/REV ── ADS1115 ── controlador ── display/encoder/USB
                                                   │
                                  SPI estático ── 2 × 74HC595
                                                   │
                                          2 × ULN2803A ── relés 12 V
```

## Módulos

### Placa RF AC-RF-100

- 340 × 220 mm, duas camadas, FR-4 1,6 mm, cobre 2 oz.
- Relé DPDT de bypass com bobina desenergizada em passagem direta.
- Sete indutores binários selecionados por relés SPDT.
- Sete capacitores binários de alta tensão para terra.
- Um relé SPDT escolhe o lado de alta ou baixa impedância para o banco C.
- Ponte tandem-match e seção de detector em blindagem removível.
- Dois 74HC595 e dois ULN2803A no extremo digital da placa; permanecem
  estáticos durante transmissão.
- Conector de controle separado do barramento de RF.

### Placa de controle AC-CTRL-100 — referência

- 160 × 100 mm, duas camadas, cobre 1 oz.
- Raspberry Pi Pico H em soquetes de 2,54 mm.
- ADS1115 para FWD, REV, tensão de entrada e temperatura.
- Regulador 5 V, proteção e distribuição de 12 V.
- Conectores traváveis para RF board, painel e PTT/inhibit.

### Placa de controle AC-CTRL-F405 — variante

- Mesma dimensão, interfaces e alimentação da AC-CTRL-100.
- Pyboard v1.1 com STM32F405RG em soquetes 2,54 mm.
- I²C2 atende ADS1115/painel; I²C1 permanece reservado ao acelerômetro MMA7660.
- microSD, RTC e FPU disponíveis para a futura porta de firmware.
- Dossiê completo em `docs/STM32F405RG/`.

### Painel

- Display OLED 2,42" 128 × 64.
- Encoder rotativo com pressão.
- Botões TUNE e BYPASS dedicados.
- LEDs POWER, RF, TUNE, FAULT.
- USB do Pico acessível pelo painel.

### Mecânica

- Chassi em alumínio de 3 mm na fonte mecânica Rev A.
- Tampa superior removível.
- Anteparo interno entre RF e digital.
- Suportes impressos somente para baixa tensão; conectores RF e placa usam metal.

## Estados seguros

1. Sem alimentação: bypass mecânico direto.
2. Boot/reset: saídas dos 74HC595 mantidas desabilitadas por pull-up.
3. Firmware sem amostra válida: bypass.
4. Potência acima de 12 W durante sintonia: congela estado, desarma e volta a
   bypass assim que a potência cair.
5. Brownout/watchdog: `R21` eleva `OE_N`, desabilita os drivers e K0 retorna ao
   bypass NC.

## Interfaces

| Interface | Sinais |
|---|---|
| J_CTRL_RF | VREL, GND, 3V3, 5V, SER, SRCLK, RCLK, OE_N, FWD, REV, FREQ, RF_TEMP |
| J_PANEL | +5V, +3V3, GND×2, I2C, encoder A/B/SW, TUNE, BYPASS, LEDs |
| J_STATION | PTT_IN, PTT_OUT e INHIBIT em lógica 3,3 V; exige adaptador externo para rádio |
| USB | alimentação de serviço e CDC; 12 V continua necessário para relés |

O conector de estação da Rev A **não é tolerante a 12 V nem isolado**. Ele é um
header de desenvolvimento em 3,3 V. Não conecte linhas PTT de um transceptor
diretamente; use um adaptador optoisolado/open-drain qualificado.
