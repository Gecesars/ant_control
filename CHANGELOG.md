# Changelog

Todas as mudanças relevantes serão registradas neste arquivo.

## [Unreleased]

### Adicionado

- Definição da Rev A para 1,8–30 MHz e 100 W PEP.
- Arquitetura modular com placas RF e de controle separadas.
- Rede L de 7 bits, ponte tandem-match e dois detectores AD8307.
- Firmware RP2040, simulador, testes e protocolo USB.
- Fontes KiCad/FreeCAD, BOM e fluxo de fabricação.
- PCBs roteadas com ERC/DRC sem violações e consistência esquema–PCB.
- Pacotes Gerber/Excellon/IPC-D-356/PDF com manifestos SHA-256.
- Gabinete espaçoso 380 × 280 × 130 mm e montagem nativa FreeCAD.
- Toolchain local reproduzível em disco de dados separado.
- Variante AC-CTRL-F405 para Pyboard v1.1/STM32F405RG, com KiCad roteado,
  footprint, BOM, pacote fabril e firmware MicroPython de bring-up.
- Dossiê `docs/STM32F405RG` com comparação Pico, pinagem, alimentação,
  mecânica, segurança, testes e plano da porta nativa.
- AC-CTRL-F405 Rev B reroteada com sinais de 0,60 mm, alimentação de 1,50 mm,
  VIN/VREL de 2,00 mm e exceção local auditada de 0,25 mm no ADS1115.
- Captura ampliada do esquemático sem campos sobrepostos e montagem Pyboard
  nativa FreeCAD/STEP com verificação dimensional e de colisões.
