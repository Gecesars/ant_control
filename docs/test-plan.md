# Plano de testes Rev A

Este plano é uma sequência de gates. Um gate reprovado bloqueia todos os
seguintes. Registre instrumentos, calibração, operador, temperatura, versão de
PCB/firmware, fotografias e resultados brutos.

## Gate 0 — automação

Execute:

```bash
./tools/run-checks.sh
```

Aceitação: testes C++, simulação, ERC, DRC, correspondência esquema/PCB, BOM,
compilação UF2 e verificação sintática Pyboard passam sem erro.

Para a AC-CTRL-F405, execute também PYB-00 a PYB-05 em
`STM32F405RG/bring-up.md` antes de TP-DC-02.

## TP-DC-01 — placa de controle sem Pico

- Fonte limitada a 100 mA e 11 V.
- Confirmar polaridade após Q1, 5,0 V na saída de U6 e ausência de aquecimento.
- Repetir em 13,8 e 15 V; testar inversão de polaridade com limite de 20 mA.

Aceitação: trilhos dentro de ±5%, fusível/proteção coerentes e consumo sem carga
< 30 mA. Não prolongue teste reverso se houver condução.

## TP-DC-02 — boot e fail-safe

- Inserir Pico ou Pyboard com K0–K15 observáveis e sem RF.
- Energizar, resetar, remover USB, forçar watchdog e remover a controladora.
- Abrir `OE_N` no controlador simulando falha de chicote.

Aceitação: nenhuma condição energiza K0 inesperadamente; `R21` mantém `OE_N`
alto e RADIO–ANTENNA continua em bypass.

## TP-DC-03 — matriz de relés

Com firmware de teste temporário e máximo de uma operação por segundo, comande
cada bit individualmente. Meça bobina, contato comum/NC/NO e palavra deslocada.

Aceitação: 16 bits correspondem a `firmware.md`; corrente de bobina dentro do
datasheet; nenhum relé vizinho opera.

## TP-RF-01 — bypass passivo com VNA

Sem alimentação, calibre VNA nos cabos e varra 1–35 MHz:

- S21 RADIO→ANTENNA;
- S11 com carga 50 Ω;
- isolamento da rede desenergizada.

Aceitação inicial: perda ≤ 0,5 dB e return loss ≥ 20 dB de 1,8–30 MHz. Salve
Touchstone.

## TP-RF-02 — estados unitários L/C

Com -10 a 0 dBm de VNA, ative separadamente cada indutor, capacitor e lado de C.
Compare impedância/fase ao valor medido.

Aceitação: referência e valor selecionado corretos; nenhuma ressonância parasita
na banda de uso do passo; desvio documentado no modelo.

## TP-RF-03 — ponte e detectores

Execute `calibration.md`. Teste carga 50 Ω e cargas de SWR conhecida nas duas
orientações.

Aceitação: erro de potência ≤ ±1 dB; directividade ≥ 30 dB meta e nunca < 25 dB;
erro de SWR ≤ 0,15 até 3:1.

## TP-RF-04 — 1 W e 5 W

Use rádio/gerador protegido e carga 50 Ω. Observe osciloscópio, leituras, consumo
e temperatura. Exercite bypass antes/depois, sem comutar durante transmissão.

Aceitação: nenhuma instabilidade; erro de potência dentro da calibração; aumento
< 10 °C após 10 minutos a 5 W.

## TP-RF-05 — banco de cargas

Com potência ≤ 5 W, teste cargas R+jX do relatório de cobertura em cada banda.
Para cada carga registre melhor estado, SWR inicial/final, tempo e número de
comutações.

Aceitação: resultados compatíveis com a matriz de cobertura; cargas fora da
região retornam a bypass sem exceder 20 s.

## TP-RF-06 — 20 W e 50 W contínuos

Somente em carga 50 Ω e estados previamente aprovados. Use ciclos de 1, 5 e
15 minutos, câmera térmica e wattímetro independente.

Aceitação: nenhum arco/odor; relés e reativos < 70 °C; PCB < 80 °C; perda dentro
da meta. Pare se houver deriva.

## TP-RF-07 — 100 W PEP

Somente após revisão assinada dos dados anteriores. Use SSB/CW intermitente com
duty cycle documentado; nunca tente sintonizar nessa potência.

Aceitação: sem arco, contato instável ou degradação; repetir TP-RF-01 depois e
comparar S-parameters. A aprovação vale somente para a configuração ensaiada.

## TP-EMC-01

Com rede estática, procure espúrios digitais de 1,8–30 MHz e suscetibilidade do
controle a RF. Teste tampa/anteparo instalados e cabos finais.

Aceitação: nenhum reset ou comutação; ruído não prejudica recepção no critério da
estação. Registre alterações de blindagem/ferrite.
