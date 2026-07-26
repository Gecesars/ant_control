# antenna-coupler

Acoplador automático de antena HF, aberto e reparável, para estações de até
100 W PEP. O projeto usa uma rede L comutada por relés, medição direcional
forward/reflected baseada em ponte tandem-match, controle por Raspberry Pi Pico
(RP2040), interface local e USB.

> **Estado: Rev A — pronto para protótipo, ainda não validado em potência.**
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

## Estrutura

- `docs/`: requisitos, arquitetura, segurança, teoria, fabricação e uso.
- `hardware/`: projetos KiCad, bibliotecas locais, BOM e saídas de fabricação.
- `firmware/`: firmware RP2040 e núcleo testável no computador.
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
entre as redes de esquema e PCB, a BOM e o binário RP2040. Os caminhos locais de
KiCad, FreeCAD, Pico SDK e compilador Arm são detectados pelos wrappers em
`tools/`. Nenhuma ferramenta proprietária é necessária.

Para regenerar fontes e entregáveis:

```bash
./tools/generate-hardware.sh
./tools/route-pcbs.sh all
./tools/generate-mechanical.sh
./tools/export-fabrication.sh
python3 tools/package_release.py
```

## Antes de fabricar

1. Leia `docs/safety.md`, `docs/manufacturing.md` e `docs/test-plan.md`.
2. Revise o esquemático e rode ERC/DRC.
3. Confirme encapsulamentos, estoque e substitutos da BOM.
4. Fabrique somente a Rev A como protótipo.
5. Faça testes sem RF, depois com VNA, 1 W, 5 W, 20 W e só então 100 W.

## Licenças

- Hardware: CERN-OHL-S-2.0.
- Firmware e ferramentas: Apache-2.0.
- Documentação: CC-BY-SA-4.0.

Consulte `LICENSES/` e os identificadores SPDX em cada fonte. Arquivos derivados
de bibliotecas KiCad conservam os termos das bibliotecas de origem.
