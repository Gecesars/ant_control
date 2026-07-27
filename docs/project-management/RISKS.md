# Registro de riscos do ant_control

| ID | Risco | Severidade | Estado | Tratamento |
|---|---|---|---|---|
| AC-R01 | footprint Pyboard não conferido fisicamente | alto | aberto | medir placa antes do pedido |
| AC-R02 | relés não qualificados em RF/100 W | crítico | aberto | ensaio progressivo de perda, tensão e temperatura |
| AC-R03 | cobertura simulada reduzida por parasitas | alto | aberto | medir L/C e recalcular matriz |
| AC-R04 | diretividade insuficiente do tandem-match | alto | aberto | ajuste e caracterização por banda |
| AC-R05 | PTT de 3,3 V ligado diretamente ao rádio | crítico | aberto | adaptador optoisolado/open-drain |
| AC-R06 | comutação com RF elevada | crítico | mitigado em projeto | validar `OE_N`, limite e fail-safe em hardware |
| AC-R07 | disponibilidade da Pyboard legada | médio | aberto | Pico como referência e BOM de sobressalentes |
| AC-R08 | 100 W gerar arco/aquecimento | crítico | aberto | inspeção e gates 1/5/20/50/100 W |
