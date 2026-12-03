🇬🇧 [English](README.md) · 🇮🇹 **Italiano** · 🇪🇸 [Español](README.es.md) · 🇫🇷 [Français](README.fr.md) · 🇩🇪 [Deutsch](README.de.md)

# AppAgent Desktop UI (BoduareLabs)

![AppAgent V2 offline USB](docs/screenshot-v2-it.png)

Desktop UI macOS per agenti che usano il computer: **V1 cloud + V2 offline USB**.
Firmata BoduareLabs. Gira su **Catalina (10.15)** in poi, Intel e Apple Silicon.

*Finestra V2: stato USB+VLM, obiettivo, piano editabile, vista numerata, log locali (mockup fedele al codice tkinter).*

![AppAgent V2 in esecuzione: piano, vista numerata e log mentre apre TextEdit](docs/demo-appagent-it.gif)

*Esecuzione V2: piano, vista numerata e log mentre apre TextEdit.*

![Pagina di presentazione](docs/screenshot-pagina-it.png)

*La dashboard di presentazione del progetto.*

## Le due versioni

| | V1 cloud (`src/appagent_ui.py`) | V2 offline USB (`src/appagent_v2_ui.py` + `src/local_agent.py`) |
|---|---|---|
| Piano da | API cloud (endpoint + key) | VLM su `127.0.0.1:8080` o template locale |
| Rete | serve internet | **mai**: guard blocca host non-localhost |
| Telefono | no | si, via `adb` USB |
| Screenshot | `screencapture` (zero dipendenze) | `screencapture` + griglia numerata |
| Esecuzione | passo/tutto, piano editabile | passo/tutto, piano editabile + riordino |
| Log | `logs/appagent-v1-*.log` | `logs/appagent-v2-*.log` + JSONL |

Comune (`src/agent_common.py`): screenshot, griglia grounding, click/type/key
(pyautogui -> cliclick/osascript -> dry-run), log. Tutto opzionale tranne tkinter.

## Avvio rapido (Catalina)

```bash
python3 --version            # python.org 3.8.x consigliato
python3 tools/check_env.py   # dice cosa manca
pip3 install -r requirements-v2.txt   # opzionali pinnati per 10.15

python3 src/appagent_ui.py       # V1 (serve APPAGENT_ENDPOINT + APPAGENT_API_KEY)
python3 src/appagent_v2_ui.py    # V2 (solo localhost + USB)
python3 src/local_agent.py "apri TextEdit" --dry   # V2 da terminale
bash tools/test_adb_vlm.sh       # test adb devices + VLM
```

Dettagli VLM/USB: `docs/setup-vlm-catalina.md`.

## Build .app / .dmg / .pkg ( sul Mac )

```bash
bash Build/crea-dmg.sh   # AppAgent-V1.app + AppAgent-V2.app -> AppAgent-1.0.0.dmg
bash Build/crea-pkg.sh   # -> AppAgent-1.0.0.pkg in /Applications
```

Firma ad-hoc (`codesign -s -`). Per distribuzione senza avvisi Gatekeeper serve
Developer ID + notarizzazione (fuori repo).

## Struttura

```
src/appagent_ui.py      V1 cloud UI
src/appagent_v2_ui.py   V2 offline UI
src/local_agent.py      V2 core: guard, planner, grounding, CLI
src/agent_common.py     screenshot/grounding/azioni/log condivisi
tools/check_env.py      controllo ambiente
tools/test_adb_vlm.sh   test adb + VLM
docs/setup-vlm-catalina.md
docs/screenshot-v2-it.png
docs/screenshot-pagina-it.png
Build/crea-dmg.sh Build/crea-pkg.sh
```

## Licenza

MIT — (c) BoduareLabs. Vedi `LICENSE`.










<p align="center">BoduareLabs ©</p>
