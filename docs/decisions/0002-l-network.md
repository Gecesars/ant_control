# ADR 0002: rede L com relés

- Status: aceito para protótipo
- Data: 2026-07-26

## Decisão

Usar sete passos binários de L e C, com o banco C comutável para qualquer lado da
indutância. Relés eletromecânicos foram escolhidos pela baixa resistência,
isolação e facilidade de reparo.

## Alternativas consideradas

- Capacitores variáveis e motores: excelente potência, mas mecânica complexa.
- Diodos PIN: rápidos, porém polarização, perdas e custo aumentam em 100 W.
- Topologia T: maior cobertura, mais perdas e espaço.

## Consequência

Há ruído e tempo de comutação; o firmware precisa limitar potência e número de
operações. O uso em RF dos relés escolhidos precisa ser qualificado no protótipo.
