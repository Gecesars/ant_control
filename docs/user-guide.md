# Guia de uso do protótipo

Este guia só se aplica a uma unidade que concluiu `test-plan.md`. A Rev A
publicada não é produto certificado e a imagem de firmware atual permanece em
bypass para bring-up.

## Instalação

1. Desligue rádio, fonte e amplificador.
2. Aterre o chassi.
3. Ligue `RADIO` ao transceptor e `ANTENNA` ao sistema de antena desbalanceado.
4. Use balun externo se a antena/linha for balanceada.
5. Ligue 11–15 Vcc em J1 com fusível de 2 A.
6. Não conecte J4 diretamente a linhas PTT do rádio.

## Sequência operacional prevista

1. Ao energizar, confirme BYPASS e ausência de FAULT.
2. Selecione potência de sintonia entre 1 e 10 W.
3. Inicie `TUNE`; mantenha portadora apenas durante a janela indicada.
4. O controlador deve aceitar somente amostra válida e abaixo de 12 W.
5. Ao obter SWR ≤ 1,5, remova a portadora antes de operar em potência normal.
6. Use `BYPASS` diante de leitura incoerente, aquecimento ou comportamento
   inesperado.

Nunca comute manualmente L/C sob transmissão. Não use modos digitais contínuos
na potência PEP nominal sem aprovação térmica específica.

## Falhas

- Sem alimentação: o sinal deve atravessar K0 em bypass NC.
- FAULT, medida inválida, sobretemperatura ou timeout: cesse RF e volte a bypass.
- Relé oscilando, odor, arco ou SWR aumentando: desligue imediatamente e siga
  `safety.md`.

Após qualquer evento de alta SWR ou arco, repita inspeção visual e TP-RF-01 antes
de recolocar a unidade em serviço.
