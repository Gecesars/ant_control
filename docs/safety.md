# Segurança

## Perigos principais

Em 100 W sobre 50 Ω há aproximadamente 70,7 V RMS, 100 V de pico e 1,41 A de
pico. Em carga reativa ou SWR elevada, tensões e correntes internas podem ser
várias vezes maiores. Capacitores, indutores, conectores e relés podem aquecer,
formar arco ou permanecer carregados.

RF em HF também pode causar queimaduras sem sensação imediata, interferir em
dispositivos médicos e expor pessoas a campos acima dos limites aplicáveis.

## Regras obrigatórias

- Nunca toque, meça com ponta comum ou abra o gabinete durante transmissão.
- Use carga fictícia não indutiva certificada e wattímetro independente.
- Faça a primeira energização com fonte limitada em corrente e sem rádio.
- Limite a sintonia a 10 W; a proteção de firmware em 12 W é uma segunda barreira,
  não autorização para exceder 10 W.
- Desligue 13,8 V, desconecte coaxiais e aguarde pelo menos 60 s antes de abrir.
- Aterre o chassi e use passa-fios/conectores fixados mecanicamente.
- Não substitua capacitores por peças de tensão, dielétrico ou corrente RF
  inferiores.
- Não use o protótipo desacompanhado.
- Não conecte `J4` diretamente ao PTT de um rádio: a Rev A expõe GPIO de 3,3 V
  sem isolamento ou tolerância a 12 V. Use adaptador externo qualificado.

## Instrumentação mínima

- multímetro CAT III em bom estado;
- fonte 13,8 V com limite de corrente;
- analisador de rede/VNA com atenuação e proteção adequadas;
- carga fictícia de 50 Ω com potência compatível;
- wattímetro/SWR meter independente;
- termopar ou câmera térmica;
- atenuadores e amostradores especificados para a potência.

## Intertravamentos

O firmware não é uma barreira de segurança suficiente. O relé de bypass precisa
ser normalmente fechado para passagem direta e a linha `RELAY_ENABLE` deve
desligar os drivers em reset. Para integração com amplificador, use `INHIBIT` e
um adaptador optoisolado/open-drain; confirme com instrumento que o amplificador
não chaveia durante mudanças de relé.

## Critério de parada

Interrompa imediatamente se ocorrer odor, ruído de arco, relé oscilando, leitura
incoerente, aumento de SWR, componente acima de 80 °C, escurecimento de PCB ou
consumo inesperado. Registre o estado e investigue sem reaplicar potência.
