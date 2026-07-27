# Status do projeto ant_control

**Projeto:** 9 — Acoplador automático de antena HF
**Data do status:** 2026-07-26
**Fase:** fontes Rev A e controladora Pyboard Rev B concluídas; fabricação e
validação física pendentes
**Saúde:** amarela — documentação e verificações digitais fortes, sem evidência
de bancada em RF

## Concluído

- [x] requisitos, arquitetura, segurança, RF, fabricação e plano de testes;
- [x] esquemáticos e PCBs da placa RF, Pico H e Pyboard v1.1;
- [x] AC-CTRL-F405 Rev B com classes de 0,60/1,50/2,00 mm e exceção local do ADS1115;
- [x] ERC/DRC, consistência de redes, BOMs e testes de software automatizados;
- [x] fontes FreeCAD e exportações STEP/STL;
- [x] imagens de esquema, PCB e 3D publicadas no README;
- [x] commit remoto de referência `680380bb3e78e3637a16625a48d7359ba904ff1b`.

## Pendente

- [ ] conferir footprint da Pyboard com placa física;
- [ ] fabricar protótipos;
- [ ] executar bring-up sem RF;
- [ ] medir bypass e estados L/C com VNA;
- [ ] calibrar tandem-match/AD8307;
- [ ] ensaiar 1 W, 5 W, 20 W, 50 W contínuos e 100 W PEP;
- [ ] portar firmware de campo para STM32 nativo;
- [ ] liberar lote piloto somente após os gates.

## Bloqueio atual

Ausência de hardware montado e evidências de VNA/potência. O projeto não está
liberado para conectar a transmissor.
