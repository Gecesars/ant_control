# Fabricação das placas

## Especificação de pedido

| Parâmetro | AC-RF-100 Rev A | AC-CTRL-100 Rev A | AC-CTRL-F405 Rev B |
|---|---:|---:|---:|
| Dimensão | 340 × 220 mm | 160 × 100 mm | 160 × 100 mm |
| Camadas | 2 | 2 | 2 |
| Material | FR-4 Tg ≥ 150 °C | FR-4 Tg ≥ 135 °C | FR-4 Tg ≥ 135 °C |
| Espessura | 1,6 mm | 1,6 mm | 1,6 mm |
| Cobre acabado | 2 oz nas duas faces | 1 oz nas duas faces | 1 oz nas duas faces |
| Acabamento | ENIG ou HASL sem chumbo | ENIG ou HASL sem chumbo | ENIG ou HASL sem chumbo |
| Máscara | duas faces | duas faces | duas faces |
| Serigrafia | duas faces | duas faces | duas faces |
| Teste elétrico | 100% obrigatório | 100% obrigatório | 100% obrigatório |
| Impedância controlada | não requerida | não requerida | não requerida |

Não permita redução automática da largura das trilhas RF nem preenchimento de
cobre sob o banco de indutores. O fabricante deve manter a geometria do Gerber.
Na AC-CTRL-F405, preserve também 0,60 mm nos sinais, 1,50 mm em 3V3/5V/GND e
2,00 mm em VIN/VREL. A fuga de 0,25 mm está restrita ao ADS1115 U1 conforme
`docs/STM32F405RG/pcb-routing-rules.md`.

## Pacote de fabricação

`hardware/fabrication/rf`, `hardware/fabrication/control` e
`hardware/fabrication/control-pyboard` contêm:

- Gerber X2 de cobre, máscara, serigrafia e contorno;
- Excellon PTH e NPTH em milímetros e mapas PDF;
- netlist IPC-D-356 para teste elétrico;
- posição CSV;
- desenho de montagem e esquema em PDF;
- BOM elétrica gerada pelo KiCad.
- manifesto `SHA256SUMS` para conferir a integridade do pacote.

Regeneração:

```bash
./tools/validate-hardware.sh
./tools/export-fabrication.sh
```

As BOMs de compra ficam em `hardware/bom/`: `antenna-coupler-rev-a.csv` para
Pico e `antenna-coupler-pyboard-v1.1.csv` para Pyboard. A BOM do KiCad não inclui
mecânica, painel, núcleos nem materiais de bobinagem.

## Revisão de pré-pedido

1. Abra todos os Gerbers em um visualizador independente.
2. Confirme contorno fechado, 340 × 220 e 160 × 100 mm.
3. Confira furos M3, conectores, relés, passo real dos capacitores e o encaixe
   físico do módulo controlador escolhido.
4. Compare o IPC-D-356 com o netlist do esquema.
5. Confirme `REV A — PROTOTYPE` nas placas originais e
   `REV B — PROTOTYPE` na AC-CTRL-F405.
6. Peça inicialmente uma unidade de cada placa.

## Critérios de recebimento

- nenhuma delaminação, curto, trilha interrompida ou máscara sobre pad;
- furos e dimensões dentro da tolerância do fabricante;
- cupom/registro confirmando cobre solicitado;
- continuidade conforme IPC-D-356;
- resistência do barramento RADIO–ANTENNA em bypass compatível com instrumento
  e contatos ainda não energizados.

Nenhuma placa recebida deve seguir diretamente ao teste de 100 W.
