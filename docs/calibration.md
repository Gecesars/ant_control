# Calibração

Calibre cada unidade; constantes nominais são insuficientes para medir SWR baixa.
Use fonte RF rastreável, atenuadores adequados, wattímetro independente, carga
50 Ω e VNA protegido.

## 1. ADC e tensão de entrada

1. Aplique 3–5 tensões DC conhecidas aos canais do ADS1115 sem ultrapassar seus
   trilhos.
2. Ajuste ganho e offset por regressão linear.
3. Para `VIN_ADC`, aplique 10,5–15,5 V em J1 e ajuste a razão efetiva de
   `R13/R15`.
4. Exija erro ≤ 1% na faixa.

## 2. Detectores forward/reverse

Com K0 em bypass e carga 50 Ω:

1. Injete 1,8; 3,5; 7,1; 14,2; 21,2 e 28,5 MHz.
2. Em cada frequência use pelo menos cinco níveis entre -10 dBm no detector e o
   máximo seguro.
3. Ajuste `V = slope × dBm + intercept`; rejeite pontos em compressão.
4. Armazene inclinação, intercepto e perda total por banda.
5. Inverta a ponte ou use carga conhecida para calibrar o canal REV.

A estrutura `DetectorCalibration` usa:

```text
detector_dbm = volts / slope_volts_per_db
             + intercept_dbm_at_zero_volts + offset_db
line_dbm     = detector_dbm + path_loss_db
```

## 3. Directividade

Em 50 Ω, meça a razão FWD/REV por banda. Corrija a polaridade de T1/T2 e a
simetria física antes de aplicar compensação matemática. Meta: ≥ 30 dB; abaixo de
25 dB a unidade falha para uso como medidor de SWR baixa.

## 4. Frequência

Aplique sinais conhecidos de 1,8 a 30 MHz entre 1 e 10 W equivalentes no
amostrador. Ajuste a janela do contador e a correção de clock. Exija erro
≤ 1 kHz e nenhuma contagem espúria sem RF.

## 5. Temperatura

Meça `RF_TEMP` junto de um termômetro em pelo menos 20 °C, 40 °C e 70 °C.
Calcule Beta/Steinhart–Hart da peça real. O corte de sintonia é 70 °C; 80 °C é
parada absoluta de ensaio.

## 6. Valores L/C

Registre valor medido, Q e SRF de L1–L7 e valor/tolerância de C1–C7. Atualize o
modelo:

```bash
python3 simulation/tuner_model.py --coverage build/coverage-measured.csv
```

O arquivo `firmware/config/calibration.example.json` documenta o formato previsto
para os dados. A imagem segura Rev A não grava calibração em flash; integração e
ensaio de persistência permanecem pendentes.
