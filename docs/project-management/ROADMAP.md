# Roadmap e gates do ant_control

| Gate | Objetivo | Estado | Evidência necessária |
|---|---|---|---|
| G0 | automação, ERC/DRC, BOM e documentação | concluído | `tools/run-checks.sh` e fontes |
| G1 | inspeção e alimentação sem módulos | pendente | relatório TP-DC-01/PYB-00/01 |
| G2 | boot, fail-safe, I²C, painel e relés | pendente | relatório de bring-up |
| G3 | bypass e estados L/C com VNA | pendente | arquivos Touchstone e relatório |
| G4 | tandem-match e calibração | pendente | curvas FWD/REV e diretividade |
| G5 | 1 W e 5 W em banco de cargas | pendente | matriz medida |
| G6 | 20 W e 50 W contínuos | pendente | perda e relatório térmico |
| G7 | 100 W PEP | pendente | ensaio progressivo aprovado |
| G8 | firmware STM32 nativo e regressão | pendente | testes/HIL nas duas controladoras |
| G9 | lote piloto | bloqueado por G1–G8 | pacote de release e unidades rastreadas |

Nenhum gate de potência pode ser antecipado.
