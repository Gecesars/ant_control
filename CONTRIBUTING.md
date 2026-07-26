# Contribuindo

Este é um equipamento de RF de potência. Toda contribuição que altere o caminho
de RF, proteção, alimentação, algoritmo de relés ou limites deve incluir:

1. justificativa técnica;
2. atualização de esquemático/BOM/documentação;
3. teste automatizado quando aplicável;
4. descrição do ensaio físico realizado ou declaração explícita de que não foi
   ensaiado;
5. atualização do status de validação em `docs/verification-matrix.md`.

Use commits pequenos, não inclua segredos, binários de ferramentas ou caches.
Artefatos derivados de fabricação só devem ser atualizados pelo script de
release e precisam corresponder ao mesmo commit dos arquivos-fonte.
