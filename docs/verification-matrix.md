# Matriz de verificação

Legenda: **Pendente**, **Simulado**, **Verificado em ferramenta**, **Ensaiado**.

| ID | Método | Estado Rev A |
|---|---|---|
| RF-01 | VNA 1,8–30 MHz | Pendente |
| RF-02 | Carga 50 Ω, potência progressiva | Pendente |
| RF-03 | Banco de cargas R+jX | Simulado |
| RF-04 | Inspeção elétrica sem alimentação | Pendente |
| RF-05 | S21 com VNA | Pendente |
| RF-06 | Fonte RF calibrada | Pendente |
| RF-07 | Gerador RF e contador de referência | Pendente |
| FW-01 | Teste unitário e hardware-in-loop | Verificado em ferramenta / Pendente HIL |
| FW-02 | Teste unitário + temporização no firmware integrado | Verificado no núcleo / Pendente integração |
| FW-03 | Teste unitário + power-cycle | Pendente implementação Rev B |
| FW-04 | Teste de bancada | Pendente; imagem Rev A inicia somente em bypass |
| FW-05 | Teste de protocolo | Parser verificado / Pendente USB em hardware |
| PYB-01 | ERC/DRC/netlist da AC-CTRL-F405 | Verificado em ferramenta |
| PYB-02 | Boot, watchdog e fail-safe STM32 | Pendente HIL |
| PYB-03 | I²C1 MMA7660 e I²C2 ADS/painel | Pendente hardware |
| PYB-04 | Porta C++ STM32 de campo | Pendente; MicroPython somente bring-up |
| ME-01 | Inspeção CAD | Verificado em ferramenta |
| ME-02 | Inspeção CAD + emissões | Verificado em ferramenta / Pendente ensaio |
| PS-01 | Fonte programável 11–15 V | Pendente |

Nenhum item pendente deve ser descrito como validado em release notes.
