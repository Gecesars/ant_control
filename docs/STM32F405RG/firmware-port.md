# Plano de portabilidade do firmware

O código de referência separa o núcleo independente de hardware da camada Pico.
A porta STM32 deve reutilizar `measurement`, `safety`, `tuner`, `protocol` e
`relay_state`, trocando apenas HAL, build e transporte.

## Fases

1. **Bring-up MicroPython:** palavra zero, watchdog, MMA7660 e diagnóstico de
   GPIO/I²C. Já fornecido em `firmware/pyboard`.
2. **HAL STM32 nativa:** GPIO, SPI1, I²C2, TIM2 input capture, USB CDC, watchdog
   independente e monotonic clock.
3. **Integração do núcleo:** compilar o mesmo C++ com testes de equivalência para
   palavra de relés, SWR, limites e busca.
4. **Logs opcionais:** microSD e RTC somente fora de janelas críticas; escrita
   nunca pode atrasar bypass ou interlock.
5. **HIL:** repetir todos os gates DC/RF e injetar reset, brownout, barramento
   I²C travado e cartão ausente/corrompido.

## Requisitos de tempo real

- usar TIM2_CH1 em PA0 para a captura de frequência;
- usar I²C2 em PB10/PB11 para ADS1115/painel;
- manter I²C1 PB6/PB7 dedicado ao MMA7660;
- desabilitar saídas antes de cada deslocamento SPI e só reabilitar após RCLK;
- proibir comutação de relé enquanto RF ou PTT estiver ativo;
- watchdog não pode depender de UI, USB, SD ou acelerômetro;
- falha de qualquer periférico retorna palavra zero e bypass.

MicroPython é intencionalmente limitado ao bring-up: coleta de lixo, latência do
interpretador e integração incompleta de interlocks não são adequadas para
declarar o equipamento pronto para campo.

## Critério de conclusão

A porta só substitui a imagem Pico quando os testes nativos passam no STM32,
existe teste HIL para todos os estados seguros e TP-DC/TP-RF são repetidos com
resultados rastreáveis. Até lá, a Pyboard é uma variante experimental.
