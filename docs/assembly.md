# Montagem da Rev A

## Preparação

Imprima o esquema, a BOM canônica e os desenhos de montagem. Separe os itens
críticos e registre fabricante, lote e valor medido. Trabalhe com proteção ESD
na área digital e sem qualquer coaxial conectado ao transmissor.

## Ordem recomendada

1. Inspecione as PCBs nuas e faça continuidade/isolação.
2. Monte na AC-CTRL-100 os resistores, diodo, capacitores, ADS1115, conectores,
   fusível, MOSFET e conversor. Deixe o Pico fora do soquete.
3. Energize a placa de controle com fonte limitada a 100 mA e confirme 5 V e
   3,3 V antes de inserir A1.
4. Monte na AC-RF-100 resistores e capacitores pequenos, U1–U7, `R21`,
   conectores e relés. Não monte ainda os bancos L/C de potência.
5. Teste o chicote e exercite cada saída a 1 Hz no máximo, sem RF. Confirme que
   reset e remoção do Pico liberam K0 para bypass.
6. Construa e meça T1/T2 como par. Mantenha sentido e polaridade identificados.
7. Construa L1–L7 conforme `inductor-build.md`; registre L, Q e SRF.
8. Monte C1–C7 e os indutores mantendo o afastamento e orientação do CAD.
9. Instale o anteparo do detector, cabos coaxiais PTFE e conectores de chassi.
10. Monte placa RF, bandeja de controle, painel e ligações de terra.

## Regras de soldagem RF

- Corte terminais somente depois de confirmar o valor.
- Use conexões curtas e largas no barramento.
- Remova fluxo e resíduos entre nós de alta RF.
- Não use abraçadeira ou parafuso ferromagnético perto das bobinas.
- Una blindagem de coaxial e anteparo ao chassi com contato de baixa impedância.
- Preserve o keep-out sem cobre/metal imediatamente sob os indutores.

## Inspeção final sem energia

- K0 desenergizado conecta RADIO a ANTENNA pelo caminho `DIRECT`.
- Não há continuidade DC entre o barramento RF e chassi onde não prevista.
- `OE_N` mede aproximadamente 10 kΩ para 3,3 V por `R21`.
- Nenhuma bobina toca tampa, blindagem ou bobina vizinha.
- O chicote pino a pino coincide com `interfaces.md`.
- J4 não está ligado diretamente a PTT de rádio.

Somente depois dessa inspeção comece `test-plan.md`.
