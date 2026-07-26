# BOM e seleção de componentes

Há duas BOMs canônicas: `hardware/bom/antenna-coupler-rev-a.csv` para Pico H e
`hardware/bom/antenna-coupler-pyboard-v1.1.csv` para Pyboard. A segunda é gerada
da primeira por `tools/generate_pyboard_bom.py`, trocando somente A1; todos os
outros itens permanecem sincronizados. Elas diferenciam componentes candidatos
de peças já qualificadas. Na Rev A, todos os itens do caminho de RF marcados
como `critical=yes` ainda precisam de validação física. Referências, quantidades
e footprints são comparados automaticamente com os netlists KiCad.

## Regras de substituição

- Relés: mesmo arranjo de contatos, bobina, footprint e margem; medir perda e
  isolação de 1,8 a 30 MHz.
- Capacitores do banco: C0G/NP0, mica prateada ou componente RF explícito;
  nunca X7R/Y5V no caminho de RF.
- Indutores: manter valor, Q, corrente, SRF e espaçamento.
- Núcleos: não substituir apenas por cor; confirmar fabricante, material e AL.
- AD8307: não aceitar peças sem rastreabilidade.
- Pico: usar versão sem rádio para reduzir emissões no compartimento.
- Pyboard: usar somente v1.1 com STM32F405RG e confirmar o encaixe dos dois
  headers 1×16 antes de fabricar em lote.

Os MPNs de capacitores de alta tensão são candidatos de engenharia e precisam
ser reconfirmados no distribuidor e no datasheet antes da compra. Quando um valor
for implementado por capacitores em paralelo, documente as referências e regenere
a BOM.

O display do painel permanece `TBD`: compre somente depois de confirmar I²C,
tensão de alimentação, nível dos pull-ups SDA/SCL, furação e área visível. A Rev
A não contém uma PCB de painel; os componentes são montados no painel e ligados
por chicote conforme `interfaces.md`.

## Fontes primárias

- AD8307: https://www.analog.com/media/en/technical-documentation/data-sheets/ad8307.pdf
- Raspberry Pi Pico: https://datasheets.raspberrypi.com/pico/pico-datasheet.pdf
- ADS1115: https://www.ti.com/lit/ds/symlink/ads1115.pdf
- SN74HC595: https://www.ti.com/lit/ds/symlink/sn74hc595.pdf
- ULN2803A: https://www.st.com/resource/en/datasheet/uln2803a.pdf
- Omron G2RL: https://components.omron.com/eu-en/sites/components.omron.com.eu/files/datasheet_pdf/J117-E1.pdf
- Omron G5LE: https://components.omron.com/eu-en/products/relays/G5LE
