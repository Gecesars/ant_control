# ADR 0001: escopo e tamanho da Rev A

- Status: aceito
- Data: 2026-07-26

## Contexto

O equipamento precisa operar em HF e 100 W sem uma montagem pequena. Uma placa
compacta elevaria acoplamento parasita, temperatura, dificuldade de retrabalho e
risco de arco.

## Decisão

Adotar gabinete de 380 × 280 × 130 mm, placa RF de 340 × 220 mm e placa de
controle separada. Componentes do caminho de RF serão THT e espaçados; SMD fica
restrito à detecção e controle.

## Consequências

O conjunto é maior e usa mais material, mas permite indutores com melhor Q,
blindagem interna, acesso de instrumentos e substituição de relés.
