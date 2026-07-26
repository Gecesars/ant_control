# Mecânica e montagem da Pyboard

O footprint da portadora foi construído a partir do desenho mecânico oficial da
família Pyboard: corpo de aproximadamente 33,0 × 41,9 mm, duas fileiras de 16
pinos em grade de 2,54 mm e espaçamento entre fileiras de 30,48 mm. A região
gráfica inclui a saliência da aba USB.

A montagem de verificação da Rev B é mantida em:

- `mechanical/native/pyboard-control-carrier-rev-b.FCStd`;
- `mechanical/step/pyboard-control-carrier-rev-b.step`;
- fonte paramétrica
  `mechanical/source/generate_pyboard_carrier_assembly.py`.

Ela posiciona a Pyboard no mesmo ponto A1 `(60, 58)` e na mesma rotação de 90°
do PCB KiCad, modela o empilhamento dos soquetes e inclui os envelopes de todos
os componentes da portadora.

## Regras de montagem

- use dois soquetes fêmea 1×16 torneados ou de perfil compatível;
- não solde a Pyboard diretamente na primeira unidade;
- mantenha acesso frontal ao Micro-USB e lateral ao microSD;
- confira a face X/Y e o pino 1 com a placa física antes de soldar;
- não coloque suporte metálico sob pads ou componentes do módulo;
- deixe altura livre para o conector USB e para remoção vertical.

`validate_pyboard_carrier.py` confere automaticamente 160 × 100 × 1,6 mm,
quatro furos M3, envelope e centro do módulo, encontro do módulo com os dois
soquetes, permanência dos componentes dentro do contorno e ausência de colisão
entre a Pyboard e os demais componentes.

O documento dimensional oficial disponível é identificado como Pyboard v1.0.
A v1.1 preserva a disposição dos headers, mas essa equivalência deve ser
confirmada fisicamente antes do pedido, pois o projeto ainda não passou por
inspeção de primeira peça.
