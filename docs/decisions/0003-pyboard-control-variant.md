# ADR-0003: variante de controle Pyboard v1.1

- Estado: aceito para protótipo
- Data: 2026-07-26

## Contexto

Deseja-se uma alternativa STM32F405RG com microSD, RTC, FPU e sensor de movimento
integrados, sem alterar a placa RF nem comprometer o fail-safe.

## Decisão

Criar uma AC-CTRL-F405 separada, mecanicamente equivalente à placa de controle,
com Pyboard v1.1 em soquetes. Preservar nomes de nets e conectores. Reservar
I²C1/X9/X10 ao MMA7660 e mover ADS1115/painel para I²C2/Y9/Y10. Alimentar `V+`
com os 5 V regulados da portadora.

O firmware MicroPython será apenas de bring-up. A controladora Pico continua a
referência até a porta STM32 nativa e a repetição dos ensaios HIL/RF.

## Consequências

A variante ganha armazenamento, RTC, FPU e acelerômetro, mas adiciona uma BOM,
um pacote fabril, uma HAL e uma matriz de qualificação. A Pyboard v1.1 é um
produto legado e sua disponibilidade aumenta o risco de reposição.
