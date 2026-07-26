# Ferramentas e reprodutibilidade

Versões usadas para gerar e validar a Rev A:

| Ferramenta | Versão |
|---|---|
| KiCad CLI/Python | 9.0.3 |
| FreeCAD | 1.0.0 |
| Freerouting | 2.2.4 |
| Pico SDK | 2.3.0 |
| Arm GNU Toolchain | 15.2.Rel1 |
| GitHub CLI | 2.96.0 |
| CMake | 3.31 ou posterior no ambiente atual |
| Ninja | 1.12 ou posterior no ambiente atual |

Os wrappers usam por padrão
`/mnt/eftx-data/cache/antenna-coupler-tools`, no mesmo disco de dados grande do
worktree e fora da partição raiz. Defina `ANTENNA_COUPLER_TOOL_ROOT` para outra
instalação local.

Comandos principais:

```bash
./tools/bootstrap-check.sh
./tools/generate-hardware.sh --schematics-only
./tools/route-pcbs.sh all
./tools/validate-hardware.sh
./tools/generate-mechanical.sh
./tools/generate-readme-images.sh
./tools/build-firmware.sh
./tools/export-fabrication.sh
./tools/run-checks.sh
python3 tools/package_release.py
```

`generate-hardware.sh` sem opção substitui as PCBs pelo estado gerado ainda não
roteado; execute `route-pcbs.sh all` em seguida. `--schematics-only` preserva as
PCBs roteadas. Para trabalhar isoladamente na variante STM32, use
`generate-hardware.sh --pyboard-only` e `route-pcbs.sh pyboard`.
