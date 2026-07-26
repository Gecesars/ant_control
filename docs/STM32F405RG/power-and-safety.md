# Alimentação e segurança

## Árvore de alimentação da variante

```text
11–15 Vcc em J1
  ├─ fusível F1 + proteção Q1/TVS ── VREL ── relés
  └─ OKI-78SR ── 5 V ── A1 V+ da Pyboard
                         └─ LDO embarcado ── 3V3 ── lógica/ADS1115
```

Embora a documentação da Pyboard aceite 3,6–16 V em `V+`, a portadora fornece
5 V regulados. Não conecte os 13,8 V da estação diretamente a `V+`: isso
eliminaria a filtragem prevista, aumentaria a dissipação no LDO e exporia o
módulo a transientes do barramento de relés.

Os dois pads `V+`, os dois `3V3` e os dois `GND` do footprint são ligados para
reduzir impedância e dar suporte mecânico. `3V3` é uma saída da Pyboard nesta
montagem; nunca a alimente com outra fonte.

## USB e fonte externa

Durante programação inicial, prefira uma única fonte:

1. retire a Pyboard da portadora e programe por USB; ou
2. desligue a entrada de 13,8 V antes de conectar USB.

O esquema oficial contém a rede de seleção/proteção USB, mas cabos, computador e
instrumentação podem introduzir caminhos de terra não previstos. Só use USB e
fonte externa simultaneamente após medir diferença de potencial e confirmar o
retorno do chassi.

## Estado seguro

- sem alimentação, K0 permanece em bypass pelos contatos NC;
- `R21` da placa RF mantém `OE_N` alto enquanto o MCU inicia ou está ausente;
- o firmware grava palavra zero antes de baixar `OE_N`;
- watchdog ou reset libera os GPIOs, permitindo que `R21` desabilite os drivers;
- o acelerômetro não autoriza transmissão nem substitui potência, SWR,
  temperatura ou interlock.

O conector `J4` continua em lógica direta de 3,3 V. Use interface
optoisolada/open-drain qualificada antes de ligar a PTT de um rádio.
