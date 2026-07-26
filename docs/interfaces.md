# Interfaces elétricas

Todos os números abaixo são números de pino do esquema e da PCB. Verifique a
orientação pelo pino 1 e pela chave mecânica do conector; não confie somente na
cor dos fios.

## Chicote RF–controle

`J3` da AC-RF-100 liga a `J2` da AC-CTRL-100 pino a pino:

| Pino | Sinal | Direção vista pelo controle | Observação |
|---:|---|---|---|
| 1 | VREL | saída | 11–15 V para bobinas |
| 2 | GND | — | retorno comum |
| 3 | 3V3 | saída | lógica da placa RF |
| 4 | 5V | saída | detectores AD8307 |
| 5 | SER | saída | dados 74HC595 |
| 6 | SRCLK | saída | clock de deslocamento |
| 7 | RCLK | saída | latch; não pulsar sob RF |
| 8 | OE_N | saída/open-safe | ativo em nível baixo; `R21` mantém alto no reset |
| 9 | FWD_V | entrada | saída analógica forward |
| 10 | REV_V | entrada | saída analógica reflected |
| 11 | FREQ | entrada | onda quadrada 3,3 V |
| 12 | RF_TEMP | entrada | divisor com NTC |

Use chicote Micro-Fit 3.0 de 12 vias com até 300 mm, pares de retorno próximos
dos sinais analógicos e alívio de tração. Faça teste de continuidade e de curto
antes de conectar qualquer placa.

## Painel — J3 das placas de controle

| Pino | Sinal | Pino | Sinal |
|---:|---|---:|---|
| 1 | 5V | 2 | GND |
| 3 | I2C_SDA | 4 | I2C_SCL |
| 5 | ENC_A | 6 | ENC_B |
| 7 | ENC_SW | 8 | TUNE_SW |
| 9 | BYPASS_SW | 10 | FAULT_LED |
| 11 | TUNE_LED | 12 | RF_LED |
| 13 | POWER_LED | 14 | 3V3 |
| 15 | GND | 16 | NC |

Os botões e o encoder fecham para GND. Cada LED do painel precisa de resistor
série próprio calculado para 3,3 V; valor inicial recomendado: 1 kΩ. O módulo
OLED deve ser configurado para I²C e aceitar 5 V na entrada de alimentação sem
elevar SDA/SCL acima de 3,3 V. Em caso de dúvida alimente-o em 3,3 V após ensaio.

## Estação — J4 da AC-CTRL-100

| Pino | Sinal | Limite Rev A |
|---:|---|---|
| 1 | PTT_IN | lógica 0–3,3 V somente |
| 2 | PTT_OUT | lógica 0–3,3 V somente |
| 3 | INHIBIT | lógica 0–3,3 V somente |
| 4 | GND | retorno |
| 5 | 3V3 | 20 mA máximos para adaptador |
| 6 | NC | não conectar |

J4 é um header de desenvolvimento direto à controladora. Ele não é isolado, não
é open-drain de alta tensão e não aceita os 12 V encontrados em alguns rádios.
Para uso na estação, interponha um adaptador optoisolado para entrada e MOSFET
open-drain protegido para saídas.

## Alimentação — J1

- Pino 1: `VIN_RAW`, +11 a +15 Vcc.
- Pino 2: GND/negativo.
- Fusível: 2 A retardado em `F1`.
- Chassi: ligado ao negativo e ao terra RF em um ponto de baixa impedância.

Não alimente simultaneamente pelo USB e por 13,8 V durante investigação de falha
sem compreender o caminho `VBUS/VSYS` do Pico H ou `VBUS/V+` da Pyboard.

## Portadora Pyboard

A pinagem completa de A1, incluindo a reserva de X9/X10 para o MMA7660 e o I²C2
em Y9/Y10, está em `STM32F405RG/pin-mapping.md`. J1–J4 permanecem compatíveis
com a placa Pico; não se deve cruzar nem reinterpretar o chicote.
