# Firmware Pyboard v1.1

Esta pasta contém uma imagem de *bring-up* MicroPython conservadora para a
controladora STM32F405RG. Ela:

- configura `OE_N` em nível alto antes de deslocar dados;
- grava a palavra de relés zero e mantém K0 no bypass mecânico NC;
- alimenta o watchdog;
- confirma que o acelerômetro MMA7660 responde;
- não sintoniza, não comanda PTT e não energiza relés automaticamente.

Copie `pinmap.py` e `main.py` para a unidade USB da Pyboard somente com o
transmissor desconectado. Faça um reset e execute os gates em
`docs/STM32F405RG/bring-up.md`. O método `write_for_test()` exige
`test_permit=True` para qualquer palavra diferente de zero; esse bloqueio é uma
barreira de bancada, não uma certificação de segurança.

O núcleo C++ em `firmware/` permanece a implementação de referência da lógica de
medição, segurança e busca. O plano de portabilidade está em
`docs/STM32F405RG/firmware-port.md`.
