🇬🇧 [English](README.md) · 🇮🇹 [Italiano](README.it.md) · 🇪🇸 **Español** · 🇫🇷 [Français](README.fr.md) · 🇩🇪 [Deutsch](README.de.md)

# AppAgent Desktop UI (BoduareLabs)

![AppAgent V2 sin conexión USB](docs/screenshot-v2-es.png)

UI de escritorio macOS para agentes que usan el ordenador: **V1 nube + V2 sin conexión USB**.
BoduareLabs ©. Funciona en **Catalina (10.15)** y posteriores — **Monterey (12)** en Mac Pro 2013 (Trashcan) incluido, Intel y Apple Silicon.

*Ventana V2: estado USB+VLM, objetivo, plan editable, vista numerada, logs locales (maqueta fiel al código tkinter).*

![AppAgent V2 en ejecución: plan, vista numerada y logs mientras abre TextEdit](docs/demo-appagent-es.gif)

*Ejecución V2: plan, vista numerada y logs mientras abre TextEdit.*

![Página de presentación](docs/screenshot-pagina-es.png)

*El panel de presentación del proyecto.*

## Las dos versiones

| | V1 nube (`src/appagent_ui.py`) | V2 sin conexión USB (`src/appagent_v2_ui.py` + `src/local_agent.py`) |
|---|---|---|
| Plan de | API en la nube (endpoint + key) | VLM en `127.0.0.1:8080` o plantilla local |
| Red | necesita internet | **nunca**: el guard bloquea hosts no-localhost |
| Teléfono | no | sí, vía `adb` USB |
| Captura | `screencapture` (cero dependencias) | `screencapture` + cuadrícula numerada |
| Ejecución | paso/todo, plan editable | paso/todo, plan editable + reordenable |
| Logs | `logs/appagent-v1-*.log` | `logs/appagent-v2-*.log` + JSONL |

Común (`src/agent_common.py`): capturas, cuadrícula de grounding, clic/teclado
(pyautogui -> cliclick/osascript -> dry-run), logs. Todo opcional excepto tkinter.

## Inicio rápido (Catalina/Monterey)

```bash
python3 --version            # se recomienda python.org 3.8.x
python3 tools/check_env.py   # dice qué falta
pip3 install -r requirements-v2.txt   # opcionales fijados para 10.15

python3 src/appagent_ui.py       # V1 (necesita APPAGENT_ENDPOINT + APPAGENT_API_KEY)
python3 src/appagent_v2_ui.py    # V2 (solo localhost + USB)
python3 src/local_agent.py "abre TextEdit" --dry   # V2 desde la terminal
bash tools/test_adb_vlm.sh       # prueba adb devices + VLM
```

Detalles VLM/USB: `docs/setup-vlm-catalina.md` (actualmente en italiano).

## Compilación .app / .dmg / .pkg (en tu Mac)

```bash
bash Build/crea-dmg.sh   # AppAgent-V1.app + AppAgent-V2.app -> AppAgent-1.0.0.dmg
bash Build/crea-pkg.sh   # -> AppAgent-1.0.0.pkg en /Applications
```

Firma ad-hoc (`codesign -s -`). Para distribuir sin avisos de Gatekeeper se necesita
Developer ID + notarización (fuera de este repo).

## Estructura

```
src/appagent_ui.py      UI V1 en la nube
src/appagent_v2_ui.py   UI V2 sin conexión
src/local_agent.py      núcleo V2: guard, planner, grounding, CLI
src/agent_common.py     capturas/grounding/acciones/logs compartidos
tools/check_env.py      comprobación del entorno
tools/test_adb_vlm.sh   prueba adb + VLM
docs/setup-vlm-catalina.md
docs/screenshot-v2-es.png
docs/screenshot-pagina-es.png
Build/crea-dmg.sh Build/crea-pkg.sh
```

## Monterey en Mac Pro 2013 (Trashcan): TIPS y SOLUCIONES

Pensado para este Mac: **Mac Pro 2013 (MacPro6,1, Trashcan) — Xeon de 6 núcleos, 64 GB de RAM, doble AMD FirePro D500 — con macOS Monterey (12.x)**, el último macOS oficial para esta máquina. Catalina sigue siendo compatible: abajo hay notas adicionales para Monterey.

- **Python correcto**: instala Python 3.11/3.12 Intel de 64 bits desde python.org (NO el Python del sistema, NO compilaciones ARM). Prueba: `python3 -c "import tkinter; print('ok')"`.
- **Inicio**: `python3 src/appagent_v2_ui.py` desde la Terminal. Si la ventana queda en blanco, relanza desde la Terminal para leer el error.
- **IA local en CPU**: las D500 no aceleran modelos — todo corre en la CPU de 6 núcleos. Con 64 GB mantén navegador + modelo abiertos: usa modelos 7B (`ollama pull qwen2.5-vl:7b`); la primera respuesta es lenta, es normal.
- **Permisos**: en el primer inicio permite Micrófono/Acceso total al disco en Ajustes del Sistema → Privacidad y Seguridad si se piden.
- **WORKAROUND para `.command`**: los archivos de GitHub pierden el permiso de ejecución → `chmod +x *.command` antes del doble clic.

## Licencia

MIT — (c) BoduareLabs. Ver `LICENSE`.










<p align="center">BoduareLabs ©</p>
