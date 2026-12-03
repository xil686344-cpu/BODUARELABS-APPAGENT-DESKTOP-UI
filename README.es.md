🇬🇧 [English](README.md) · 🇮🇹 [Italiano](README.it.md) · 🇪🇸 **Español** · 🇫🇷 [Français](README.fr.md) · 🇩🇪 [Deutsch](README.de.md)

# AppAgent Desktop UI (BoduareLabs)

![AppAgent V2 sin conexión USB](docs/screenshot-v2-es.png)

UI de escritorio macOS para agentes que usan el ordenador: **V1 nube + V2 sin conexión USB**.
Firmada por BoduareLabs. Funciona en **Catalina (10.15)** y posteriores, Intel y Apple Silicon.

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

## Inicio rápido (Catalina)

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

## Licencia

MIT — (c) BoduareLabs. Ver `LICENSE`.










<p align="center">BoduareLabs ©</p>
