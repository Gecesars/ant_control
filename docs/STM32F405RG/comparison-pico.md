# Pyboard v1.1 versus Raspberry Pi Pico H

| Critério | Pyboard v1.1 | Pico H da Rev A | Impacto no acoplador |
|---|---|---|---|
| MCU | STM32F405RG, Cortex-M4F, 1 núcleo, 168 MHz | RP2040, Cortex-M0+, 2 núcleos, 133 MHz | STM32 tem FPU; Pico permite separar tarefas entre núcleos |
| Memória | 1 MB flash interna, 192 KB SRAM | 2 MB flash externa, 264 KB SRAM | Ambas bastam; Pico tem mais RAM |
| Cálculo | FPU de precisão simples e DSP | Sem FPU | Pyboard acelera calibração/logaritmos em ponto flutuante |
| Temporização | TIM2 de 32 bits em X1 | PIO/contadores programáveis | Ambos medem frequência; implementações são diferentes |
| ADC | periféricos ADC de 12 bits do STM32 | ADC de 12 bits do RP2040 | O projeto usa ADS1115 externo em ambas para manter a cadeia igual |
| Movimento | MMA7660, acelerômetro de 3 eixos | nenhum sensor de movimento | Útil para log de impacto/orientação, não para proteção RF |
| Armazenamento | slot microSD embarcado | não embarcado | Pyboard facilita logs de ensaio |
| RTC | cristal de 32,768 kHz e entrada de bateria | RTC do RP2040, sem bateria no Pico H | Pyboard registra eventos mesmo sem host, após qualificação |
| USB | Micro-AB | Micro-B | Ambos servem para serviço/console |
| Ambiente principal | MicroPython ou firmware STM32 nativo | Pico SDK C/C++ | MicroPython é ótimo para bring-up; C/C++ é preferível para campo |
| Alimentação da placa | `V+` aceita 3,6–16 V; portadora fornece 5 V regulados | `VSYS` aceita aproximadamente 1,8–5,5 V; portadora fornece 5 V | Não aplicar 13,8 V diretamente em nenhuma montagem do acoplador |
| Disponibilidade | produto legado; loja oficial consultada sem estoque | ecossistema atual e amplamente distribuído | Pico permanece a referência de menor risco de reposição |

## Decisão

A Pyboard não substitui automaticamente o Pico. Ela é uma alternativa útil
quando microSD, RTC, FPU e o acelerômetro trazem valor ao ensaio. O Pico H
permanece a controladora de referência da Rev A por ter firmware C++ já
integrado, maior disponibilidade e PIO conveniente.

Para controle em campo, a escolha do módulo não muda os limites: relés não podem
comutar sob RF, `OE_N` precisa de fail-safe físico e a sintonia autônoma só pode
ser liberada depois da validação de bancada.
