# Saídas de fabricação

Estes arquivos são exportações reproduzíveis dos projetos KiCad Rev A. Execute
`./tools/validate-hardware.sh` antes de usar e `./tools/export-fabrication.sh`
para regenerá-los.

Cada diretório contém Gerber X2 de duas camadas, furação Excellon separada
PTH/NPTH, mapa de furos, netlist IPC-D-356, posição de componentes, desenho de
montagem, esquema em PDF e uma BOM elétrica exportada pelo KiCad. A BOM de compra
canônica continua sendo `hardware/bom/antenna-coupler-rev-a.csv`.

Não envie estes arquivos a uma fábrica como produto qualificado: a Rev A é um
protótipo ainda sujeito a inspeção de footprint e ensaio físico de RF.
