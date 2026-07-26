# Projeto de RF

## Rede de casamento

O barramento de RF contém uma indutância série e uma capacitância shunt. O relé
`K15` escolhe se o banco C fica no lado RADIO ou ANTENNA. Isso implementa as duas
orientações da rede L.

| Bit | L nominal | Construção inicial |
|---|---:|---|
| 0 | 0,10 µH | ar, fio cobre estanhado AWG14 |
| 1 | 0,22 µH | ar, AWG14 |
| 2 | 0,47 µH | ar, AWG14 |
| 3 | 1,0 µH | T130-2, AWG16 |
| 4 | 2,2 µH | T130-2, AWG16 |
| 5 | 4,7 µH | T130-2, AWG16 |
| 6 | 10 µH | T130-2, AWG16 |

| Bit | C nominal | Tecnologia |
|---|---:|---|
| 0 | 47 pF | mica/C0G ≥ 500 V |
| 1 | 100 pF | mica/C0G ≥ 500 V |
| 2 | 220 pF | mica/C0G ≥ 500 V |
| 3 | 470 pF | mica/C0G ≥ 500 V |
| 4 | 1.000 pF | mica/C0G ≥ 1 kV |
| 5 | 2.200 pF | mica/C0G ≥ 1 kV |
| 6 | 4.700 pF | mica/C0G ≥ 1 kV |

A soma é 18,69 µH e 8.737 pF. Os valores são aproximadamente binários, mas o
firmware sempre usa a tabela medida na calibração.

## Layout

- Trilhas RF nominais de 5 mm e cobre de 2 oz; neck-down curto somente onde a
  largura do pad do relé/transformador exigir.
- Nada de plano de terra imediatamente sob indutores.
- Núcleos adjacentes girados 90° e afastados pelo menos 25 mm.
- Relé ao lado de cada reativo; laço de bypass curto.
- Banco C retorna a uma faixa de terra larga com múltiplos parafusos ao chassi.
- Detector em compartimento blindado a montante da rede.
- Controle entra por feedthrough/flat cable longe do conector ANTENNA.

## Ponte tandem-match

`T1` mede corrente e `T2` tensão. Os enrolamentos secundários, casados e com
polaridade correta, produzem soma (FWD) e diferença (REV). Cada porta usa pad T
de 20 dB antes do AD8307. A relação inicial é 1:20; o valor final é definido por
calibração, não apenas por cálculo.

Com carga de 50 Ω, ajuste físico/polaridade para maximizar directividade. A meta
é pelo menos 30 dB de directividade em cada banda. Abaixo disso, SWR baixa será
dominada pelo erro da ponte.

## Limites de modelo

O simulador concentrado prevê 77 das 91 cargas de qualificação com SWR ≤ 1,5.
As 14 exceções concentram-se em cargas extremas, especialmente em 28 MHz. Isso é
uma declaração de cobertura, não um defeito escondido. A tabela real será refeita
com os valores medidos e parasitas extraídos por VNA.
