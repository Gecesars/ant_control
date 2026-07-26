# Controladora STM32F405RG — Pyboard v1.1

Esta variante substitui o Raspberry Pi Pico H da AC-CTRL-100 por uma MicroPython
Pyboard v1.1, preservando a placa RF, os chicotes, o painel e a filosofia
fail-safe. A placa portadora `AC-CTRL-F405 Rev B` mede 160 × 100 mm e usa a
Pyboard em dois soquetes fêmea 1×16 de passo 2,54 mm.

## O que a Pyboard oferece

- STM32F405RGT6, Cortex-M4F a 168 MHz;
- 1 MB de flash e 192 KB de SRAM;
- USB Micro-AB, slot microSD e RTC com entrada de bateria;
- conversores ADC de 12 bits, DAC e timers avançados;
- acelerômetro MMA7660 de três eixos conectado internamente ao I²C1;
- regulador 3,3 V embarcado.

O MMA7660 é frequentemente descrito informalmente como “IMU”, mas tecnicamente
é somente um acelerômetro: não mede velocidade angular e não contém giroscópio
ou magnetômetro. No acoplador ele pode registrar impacto/orientação durante
ensaio; não participa da malha de proteção RF.

## Entregáveis

- KiCad:
  `hardware/control-board-pyboard/antenna-coupler-control-pyboard.kicad_*`;
- footprint local: `AC_RF:Pyboard_v1.1_Dual_1x16`;
- BOM: `hardware/bom/antenna-coupler-pyboard-v1.1.csv`;
- Gerbers e documentação fabril: `hardware/fabrication/control-pyboard`;
- montagem 3D verificada:
  `mechanical/native/pyboard-control-carrier-rev-b.FCStd` e
  `mechanical/step/pyboard-control-carrier-rev-b.step`;
- firmware de bring-up: `firmware/pyboard`;
- pinagem, alimentação, bring-up, portabilidade e comparação nesta pasta.

## Estado

O esquema, o PCB, as larguras de trilha, a consistência das redes e os
envelopes mecânicos são verificados automaticamente. A Rev B não contém
trilhas de 0,20 mm: sinais usam 0,60 mm, alimentação lógica usa 1,50 mm e
VIN/VREL usam 2,00 mm. A única fuga fina é a região local de 0,25 mm do
ADS1115 VSSOP-10, limitada e auditada por script.

A variante ainda é um protótipo não ensaiado: o footprint deve ser conferido
contra uma Pyboard física antes do pedido e os mesmos gates de RF da Rev A
continuam obrigatórios.

## Índice

- [Comparação com Raspberry Pi Pico](comparison-pico.md)
- [Mapeamento de pinos](pin-mapping.md)
- [Regras e auditoria do roteamento Rev B](pcb-routing-rules.md)
- [Alimentação e segurança](power-and-safety.md)
- [Bring-up da placa](bring-up.md)
- [Plano de portabilidade do firmware](firmware-port.md)
- [Mecânica e montagem](mechanical.md)
- [Fontes primárias](sources.md)
