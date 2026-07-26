# Checklist de release

Uma release de projeto pode publicar fontes verificadas por ferramentas. Uma
release de hardware qualificado exige, adicionalmente, os ensaios físicos da
matriz de verificação.

## Fontes e automação

- árvore Git limpa e tag assinada;
- `./tools/run-checks.sh` sem erro;
- `./tools/generate-mechanical.sh` sem erro;
- versões em `toolchain.md` registradas;
- esquemas, PCBs e FreeCAD abrem nas versões declaradas;
- documentação sem links relativos quebrados.

## Fabricação

- Gerbers visualizados independentemente;
- contornos e furos conferidos;
- ERC/DRC sem violações;
- cada esquema e PCB com as mesmas redes: RF, Pico e Pyboard;
- duas BOMs canônicas coerentes com RF e a controladora correspondente;
- `SHA256SUMS` conferido depois da transferência.

## Hardware físico

- número de série e revisão registrados;
- todos os gates de `test-plan.md` executados em ordem;
- calibração vinculada à unidade;
- dados brutos preservados;
- desvios e retrabalho documentados;
- matriz de verificação atualizada sem promover resultados simulados a ensaiados.
