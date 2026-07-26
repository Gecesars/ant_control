# Fabricação das placas

## Especificação de pedido

| Parâmetro | AC-RF-100 | AC-CTRL-100 |
|---|---:|---:|
| Dimensão | 340 × 220 mm | 160 × 100 mm |
| Camadas | 2 | 2 |
| Material | FR-4 Tg ≥ 150 °C | FR-4 Tg ≥ 135 °C |
| Espessura | 1,6 mm | 1,6 mm |
| Cobre acabado | 2 oz nas duas faces | 1 oz nas duas faces |
| Acabamento | ENIG ou HASL sem chumbo | ENIG ou HASL sem chumbo |
| Máscara | duas faces | duas faces |
| Serigrafia | duas faces | duas faces |
| Teste elétrico | 100% obrigatório | 100% obrigatório |
| Impedância controlada | não requerida | não requerida |

Não permita redução automática da largura das trilhas RF nem preenchimento de
cobre sob o banco de indutores. O fabricante deve manter a geometria do Gerber.

## Pacote de fabricação

`hardware/fabrication/rf` e `hardware/fabrication/control` contêm:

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

A BOM de compra é `hardware/bom/antenna-coupler-rev-a.csv`; a BOM do KiCad não
inclui mecânica, painel, núcleos nem materiais de bobinagem.

## Revisão de pré-pedido

1. Abra todos os Gerbers em um visualizador independente.
2. Confirme contorno fechado, 340 × 220 e 160 × 100 mm.
3. Confira furos M3, conectores, relés e passo real dos capacitores comprados.
4. Compare o IPC-D-356 com o netlist do esquema.
5. Marque claramente `REV A — PROTOTYPE`.
6. Peça inicialmente uma unidade de cada placa.

## Critérios de recebimento

- nenhuma delaminação, curto, trilha interrompida ou máscara sobre pad;
- furos e dimensões dentro da tolerância do fabricante;
- cupom/registro confirmando cobre solicitado;
- continuidade conforme IPC-D-356;
- resistência do barramento RADIO–ANTENNA em bypass compatível com instrumento
  e contatos ainda não energizados.

Nenhuma placa recebida deve seguir diretamente ao teste de 100 W.
