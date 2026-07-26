# Regras de roteamento — AC-CTRL-F405 Rev B

A Rev B foi recriada a partir da fonte paramétrica KiCad para eliminar as
trilhas longas de 0,20 mm da primeira iteração. As regras abaixo estão
registradas no projeto `.kicad_pro`, no gerador
`hardware/scripts/generate_kicad.py` e no validador
`hardware/scripts/validate_net_consistency.py`.

## Classes de rede

| Classe | Redes principais | Trilha | Via | Furo | Folga |
|---|---|---:|---:|---:|---:|
| `Default` | GPIO, LEDs, SPI e comandos | 0,60 mm | 1,20 mm | 0,60 mm | 0,20 mm |
| `ANALOG` | FWD, REV, temperatura, VIN_ADC, FREQ e I²C2 | 0,60 mm | 1,20 mm | 0,60 mm | 0,19 mm |
| `POWER` | 3V3, 5V e GND | 1,50 mm | 1,80 mm | 0,90 mm | 0,20 mm |
| `RELAY_POWER` | VIN_RAW, VIN_FUSED e VREL | 2,00 mm | 2,00 mm | 1,00 mm | 0,20 mm |

A folga de 0,19 mm da classe `ANALOG` existe somente para acomodar o
encapsulamento VSSOP-10 de passo 0,50 mm. Fora da fuga imediata do U1 o
roteador determinístico usa margem de obstáculo de pelo menos 0,21 mm.

## Única exceção de largura

O ADS1115 U1 usa VSSOP-10 de passo 0,50 mm. É fisicamente impossível chegar a
cada pad com 0,60 mm. Portanto:

- somente a fuga local do U1 pode usar 0,25 mm;
- os segmentos devem estar travados, inteiramente dentro da região de 4 mm ao
  redor do encapsulamento e ter no máximo 4 mm;
- as vias locais são 0,80/0,40 mm;
- imediatamente após a fuga a trilha volta a 0,60, 1,50 ou 2,00 mm conforme a
  classe;
- o validador rejeita qualquer trilha abaixo de 0,60 mm fora dessa região.

Não existe trilha de 0,20 mm na AC-CTRL-F405 Rev B.

## Resultado medido no arquivo roteado

| Largura | Segmentos | Comprimento total | Uso |
|---:|---:|---:|---|
| 0,25 mm | 18 | 30,0 mm | somente fan-out travado do U1; maior segmento 2,83 mm |
| 0,60 mm | 178 | 2.249,3 mm | sinais digitais, analógicos e I²C |
| 1,50 mm | 107 | 884,6 mm | 3V3, 5V e GND |
| 2,00 mm | 20 | 210,0 mm | entrada e alimentação dos relés |

As vias roteadas são 1,20/0,60 mm, 1,80/0,90 mm ou 2,00/1,00 mm conforme a
classe. As oito vias 0,80/0,40 mm pertencem exclusivamente ao fan-out local do
U1.

## Verificação e regeneração

```bash
./tools/generate-hardware.sh --pyboard-only
./tools/route-pcbs.sh pyboard
./tools/validate-hardware.sh
```

O aceite exige ERC sem violações, DRC sem violações, zero pads desconectados,
igualdade entre nets do esquema e PCB e aprovação das regras físicas do
validador. O Gerber deve ser produzido diretamente do arquivo aprovado; o
fabricante não pode aplicar redução automática de trilha.
