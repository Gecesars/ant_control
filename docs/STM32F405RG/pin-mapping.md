# Mapeamento de pinos da Pyboard v1.1

Os números `A1` são os pads do footprint da portadora; `Xn` e `Yn` são as
marcações da Pyboard. Os nets continuam iguais aos da placa Pico.

| A1 | Pyboard / MCU | Net | Função |
|---:|---|---|---|
| 32 | X1 / PA0 / TIM2_CH1 | FREQ | captura de frequência |
| 28 | X5 / PA4 | RCLK | latch dos 74HC595 |
| 27 | X6 / PA5 | SRCLK | clock dos 74HC595 |
| 26 | X7 / PA6 | OE_N | habilitação ativa baixa |
| 25 | X8 / PA7 | SER | dados dos 74HC595 |
| 1 | Y1 / PC6 | ENC_A | encoder A |
| 2 | Y2 / PC7 | ENC_B | encoder B |
| 3 | Y3 / PB8 | ENC_SW | botão do encoder |
| 4 | Y4 / PB9 | TUNE_SW | botão TUNE |
| 5 | Y5 / PB12 | BYPASS_SW | botão BYPASS |
| 6 | Y6 / PB13 | PTT_IN | entrada lógica de estação |
| 7 | Y7 / PB14 | PTT_OUT | saída lógica de estação |
| 8 | Y8 / PB15 | INHIBIT | saída lógica de inibição |
| 9 | Y9 / PB10 / I2C2_SCL | I2C_SCL | ADS1115 e painel |
| 10 | Y10 / PB11 / I2C2_SDA | I2C_SDA | ADS1115 e painel |
| 11 | Y11 / PB0 | POWER_LED | LED POWER |
| 12 | Y12 / PB1 | RF_LED | LED RF |
| 22 | X11 / PC4 | FAULT_LED | LED FAULT |
| 21 | X12 / PC5 | TUNE_LED | LED TUNE |
| 14, 19 | GND | GND | retorno |
| 15, 18 | 3V3 | 3V3 | saída regulada da Pyboard |
| 16, 17 | V+ | 5V | entrada de 5 V regulados |

Pads 13 e 20 são `RST`. X2–X4 ficam livres nesta revisão.

## Reserva obrigatória do acelerômetro

X9/PB6 e X10/PB7 são I²C1 e já atendem ao MMA7660 embarcado. Por isso nenhum
chicote da portadora usa esses pinos. ADS1115 e painel foram deslocados para
I²C2 em Y9/Y10, evitando conflito com `pyb.Accel`.

O MMA7660 normalmente responde no endereço I²C de 7 bits `0x4C`. Use a classe
`pyb.Accel` no bring-up para preservar a configuração suportada pela Pyboard.

## Comparação direta dos sinais essenciais

| Net | Pico H | Pyboard v1.1 |
|---|---|---|
| SER | GP2 | X8 / PA7 |
| SRCLK | GP3 | X6 / PA5 |
| RCLK | GP4 | X5 / PA4 |
| OE_N | GP5 | X7 / PA6 |
| FREQ | GP6 | X1 / PA0 |
| I2C_SDA | GP8 | Y10 / PB11 |
| I2C_SCL | GP9 | Y9 / PB10 |
