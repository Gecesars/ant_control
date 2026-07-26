# ant_control — antenna-coupler

Repositório oficial: [Gecesars/ant_control](https://github.com/Gecesars/ant_control).

Acoplador automático de antena HF, aberto e reparável, para estações de até
100 W PEP. O projeto usa uma rede L comutada por relés, medição direcional
forward/reflected baseada em ponte tandem-match e controladora intercambiável:
Raspberry Pi Pico H (RP2040) ou Pyboard v1.1 (STM32F405RG), com interface local
e USB.

> **Estado: placas originais Rev A e controladora Pyboard Rev B — protótipos,
> ainda não validados em potência.**
> Os arquivos foram verificados por ferramentas, simulação e testes de software,
> mas o conjunto ainda precisa ser montado e ensaiado com VNA, carga fictícia e
> potência crescente. Não conecte um transmissor ou amplificador antes de cumprir
> o plano de testes.

## Escopo da Rev A

| Item | Especificação de projeto |
|---|---|
| Faixa | 1,8 a 30 MHz |
| Impedância nominal | 50 Ω |
| Potência | 100 W PEP SSB/CW intermitente; 50 W contínuos alvo |
| Potência durante sintonia | 1 a 10 W; corte de segurança em 12 W |
| Topologia | Rede L, 7 indutores + 7 capacitores, lado do capacitor comutável |
| Passos | 0,10–18,69 µH e 47–8.737 pF, 128 combinações por banco |
| Meta de casamento | SWR ≤ 1,5:1 quando a carga estiver na região alcançável |
| Interface | Display 2,42", encoder, TUNE/BYPASS, USB CDC |
| Alimentação | 11–15 Vcc, 2 A, negativo no chassi |
| Gabinete | Alumínio, 380 × 280 × 130 mm, seção RF blindada |
| Placas | RF 340 × 220 mm; controle 160 × 100 mm |
| Controladoras | Pico H Rev A; portadora Pyboard v1.1 AC-CTRL-F405 Rev B |

## Galeria do projeto

As dez imagens abaixo são geradas diretamente das fontes KiCad e FreeCAD por
`./tools/generate-readme-images.sh`. Os esquemas são recortados ao conteúdo
para manter o desenho legível; a vista Pyboard 3D vem da montagem FCStd/STEP
dimensional verificada.

| Pico H — esquema | Pyboard v1.1 — esquema |
|---|---|
| ![Esquema da controladora Pico H](docs/images/01-pico-schematic.png) | ![Esquema da controladora Pyboard v1.1](docs/images/04-pyboard-schematic.png) |

| Pico H — PCB | Pyboard v1.1 — PCB |
|---|---|
| ![Layout do PCB Pico H](docs/images/02-pico-pcb-layout.png) | ![Layout do PCB Pyboard](docs/images/05-pyboard-pcb-layout.png) |

| Pico H — vista 3D | Pyboard v1.1 — vista 3D |
|---|---|
| ![Vista 3D do PCB Pico H](docs/images/03-pico-pcb-3d.png) | ![Vista 3D do PCB Pyboard](docs/images/06-pyboard-pcb-3d.png) |

| Placa RF — esquema | Placa RF — PCB |
|---|---|
| ![Esquema da placa RF](docs/images/07-rf-schematic.png) | ![Layout do PCB RF](docs/images/08-rf-pcb-layout.png) |

| Placa RF — vista 3D | Gabinete — estrutura FreeCAD |
|---|---|
| ![Vista 3D da placa RF](docs/images/09-rf-pcb-3d.png) | ![Vista 3D explodida do gabinete](docs/images/10-enclosure-freecad-3d.png) |

## Estrutura

- `docs/`: requisitos, arquitetura, segurança, teoria, fabricação, uso e o
  dossiê `STM32F405RG/`.
- `hardware/`: projetos KiCad, bibliotecas locais, BOM e saídas de fabricação.
- `firmware/`: firmware RP2040, bring-up Pyboard e núcleo testável no computador.
- `mechanical/`: fontes FreeCAD e exportações STEP/STL.
- `simulation/`: modelo da rede L, cargas e relatórios de cobertura.
- `tools/`: validações e exportações reproduzíveis.
- `.github/`: CI e checklist de revisão para colaboração.

## Começo rápido para desenvolvimento

```bash
./tools/bootstrap-check.sh
./tools/run-checks.sh
```

`run-checks.sh` testa o núcleo no computador, a simulação, ERC/DRC, a igualdade
entre as redes dos três esquemas/PCBs, ambas as BOMs, o binário RP2040 e a
sintaxe do bring-up Pyboard. Os caminhos locais de KiCad, FreeCAD, Pico SDK e
compilador Arm são detectados pelos wrappers em `tools/`. Nenhuma ferramenta
proprietária é necessária.

Para regenerar fontes e entregáveis:

```bash
./tools/generate-hardware.sh
./tools/route-pcbs.sh all
./tools/generate-mechanical.sh
./tools/export-fabrication.sh
python3 tools/package_release.py
```

Para regenerar somente a variante STM32 sem substituir as PCBs originais:

```bash
./tools/generate-hardware.sh --pyboard-only
./tools/route-pcbs.sh pyboard
```

## Antes de fabricar

1. Leia `docs/safety.md`, `docs/manufacturing.md` e `docs/test-plan.md`.
2. Revise o esquemático e rode ERC/DRC.
3. Confirme encapsulamentos, estoque e substitutos da BOM.
4. Fabrique somente unidades de protótipo: Rev A nas placas originais e Rev B
   na portadora Pyboard.
5. Faça testes sem RF, depois com VNA, 1 W, 5 W, 20 W e só então 100 W.

## Licenças

- Hardware: CERN-OHL-S-2.0.
- Firmware e ferramentas: Apache-2.0.
- Documentação: CC-BY-SA-4.0.

Consulte `LICENSES/` e os identificadores SPDX em cada fonte. Arquivos derivados
de bibliotecas KiCad conservam os termos das bibliotecas de origem.
