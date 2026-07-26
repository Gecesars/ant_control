# Requisitos da Rev A

## 1. Objetivo

Construir um acoplador automático em linha entre transceptor HF de 50 Ω e antena
desbalanceada/coaxial, capaz de reduzir a SWR vista pelo rádio sem exigir
miniaturização da seção de potência. A Rev A prioriza segurança, reparabilidade,
componentes obtíveis e espaço para instrumentação.

## 2. Requisitos funcionais

| ID | Requisito | Critério de aceitação |
|---|---|---|
| RF-01 | Operar entre 1,8 e 30 MHz | Varredura VNA em bypass e estados de teste |
| RF-02 | Suportar 100 W PEP | Ensaio progressivo conforme TP-RF-07 |
| RF-03 | Sintonia automática | SWR final ≤ 1,5 em cargas de qualificação alcançáveis |
| RF-04 | Bypass seguro | Estado sem alimentação liga RADIO diretamente a ANTENNA |
| RF-05 | Perda baixa | ≤ 0,5 dB em bypass; ≤ 1,0 dB casado, meta |
| RF-06 | Medir forward/reverse | Erro de potência ≤ ±1 dB após calibração |
| RF-07 | Detectar frequência | Erro ≤ 1 kHz de 1,8 a 30 MHz acima de 1 W |
| FW-01 | Não comutar em alta potência | Abortar/impedir acima de 12 W |
| FW-02 | Limitar tempo de sintonia | Retornar a bypass após 20 s sem solução |
| FW-03 | Memorizar soluções | Pelo menos 100 posições não voláteis |
| FW-04 | Controle local | Encoder, TUNE, BYPASS e display |
| FW-05 | Controle USB | CDC com protocolo versionado e comandos seguros |
| ME-01 | Não miniaturizar RF | PCB RF nominal de 340 × 220 mm |
| ME-02 | Blindagem | Compartimentos RF e digital separados |
| PS-01 | Alimentação de estação | 11–15 Vcc, proteção reversa e transientes |

## 3. Limites deliberados

- Não casa antenas balanceadas diretamente; use balun externo adequado.
- Não é para amplificadores acima de 100 W na Rev A.
- Não comuta relés durante modos digitais contínuos ou acima de 12 W.
- Não promete casamento de qualquer impedância em toda a faixa. A cobertura
  depende da frequência, Q dos componentes e perdas da carga.
- Não é equipamento homologado, certificado ou comercial.

## 4. Condições ambientais de projeto

- Uso interno, bancada/shack, 0 a 40 °C.
- Umidade não condensante.
- Chassi aterrado ao terra de proteção/RF.
- Ventilação natural; aumento forçado se ensaios térmicos exigirem.

## 5. Decisões de dimensão

O gabinete nominal é 380 × 280 × 130 mm. A placa RF ocupa 340 × 220 mm com:

- corredores de pelo menos 10 mm entre indutores;
- trilha RF nominal de 5 mm, cobre de 2 oz, com neck-down local somente nos pads;
- keep-out digital de 25 mm;
- relés THT e capacitores de pelo menos 500 Vcc;
- acesso a pontos de teste sem remover a placa.
