# Simulação

`tuner_model.py` implementa o circuito concentrado da rede L com perdas de
primeira ordem (`Q_L=100`, `Q_C=1000`). Ele serve para:

- verificar a ordem e soma dos bancos binários;
- estimar a região de casamento;
- criar cargas de teste para o algoritmo;
- evitar mudanças de BOM que eliminem cobertura básica.

O modelo não inclui capacitância de contatos, acoplamento entre indutores,
indutância de trilhas, SRF, saturação, corona ou dependência térmica. Portanto,
não substitui simulação EM/VNA.

```bash
python3 simulation/tuner_model.py --frequency 7100000 --load-r 25 --load-x 50
python3 simulation/tuner_model.py --coverage build/coverage.csv
```
