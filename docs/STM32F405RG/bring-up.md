# Bring-up da AC-CTRL-F405

Execute na ordem. Uma falha bloqueia as etapas seguintes.

## PYB-00 — inspeção sem energia

- confirme a orientação dos headers X/Y e o pino 1 do footprint;
- meça ausência de curto entre 5V, 3V3 e GND;
- confirme X9/X10 sem ligação externa;
- confirme continuidade de ambos os pads V+, 3V3 e GND;
- inspecione solda sob a Pyboard e folga do USB/microSD.

## PYB-01 — fonte sem módulo

Alimente J1 com 11 V e limite de 100 mA. Verifique VREL e 5,0 V, depois repita em
13,8 V e 15 V. O rail 3V3 não existirá sem a Pyboard. Aceitação: nenhum
aquecimento e 5 V dentro de ±5%.

## PYB-02 — primeiro boot isolado

Programe `firmware/pyboard/pinmap.py` e `main.py` por USB fora da portadora.
Desconecte USB, instale o módulo com a alimentação desligada e mantenha J2/J4 e
o transmissor desconectados. Energize com limite de 250 mA.

Aceitação: 3V3 dentro de ±3%, `OE_N` alto durante reset e palavra zero após boot.

## PYB-03 — fail-safe

Observe `OE_N`, SER, SRCLK e RCLK com analisador lógico. Force reset, watchdog e
remoção de alimentação. Remova o módulo com tudo desligado e confirme que R21
mantém `OE_N` alto na placa RF.

Aceitação: K0 nunca energiza espontaneamente e RADIO–ANTENNA permanece em
bypass.

## PYB-04 — I²C e acelerômetro

No REPL:

```python
from pyb import Accel, I2C
accel = Accel()
(accel.x(), accel.y(), accel.z())
i2c2 = I2C(2, I2C.CONTROLLER)
i2c2.scan()
```

O primeiro teste deve retornar amostras que mudam com a orientação. O scan do
I²C2 deve encontrar o ADS1115 e o painel, conforme montados, sem interferir no
MMA7660 do I²C1. Não use os dados crus como valores de `g` sem calibração.

## PYB-05 — relés

Com zero RF e PTT fisicamente inibido, siga TP-DC-03. Autorize uma única palavra
por vez com `write_for_test(word, test_permit=True)`, no máximo uma operação por
segundo. Ao fim, execute `force_bypass()`.

Depois desses gates, continue em `docs/test-plan.md`. Nenhum resultado por
software substitui VNA, carga fictícia e subida progressiva de potência.
