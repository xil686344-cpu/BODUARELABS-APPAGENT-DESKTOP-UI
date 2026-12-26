🇬🇧 **English** · 🇮🇹 [Italiano](README.it.md) · 🇪🇸 [Español](README.es.md) · 🇫🇷 [Français](README.fr.md) · 🇩🇪 [Deutsch](README.de.md)

# AppAgent Desktop UI (BoduareLabs)

![AppAgent V2 offline USB](docs/screenshot-v2-en.png)

macOS desktop UI for agents that use the computer: **V1 cloud + V2 offline USB**.
BoduareLabs ©. Runs on **Catalina (10.15)** and later — including **Monterey (12)** on Mac Pro 2013 (Trashcan), Intel and Apple Silicon.

*V2 window: USB+VLM status, goal, editable plan, numbered view, local logs (mockup faithful to the tkinter code).*

![AppAgent V2 running: plan, numbered view and logs while opening TextEdit](docs/demo-appagent-en.gif)

*V2 run: plan, numbered view and logs while opening TextEdit.*

![Intro page](docs/screenshot-pagina-en.png)

*The project's presentation dashboard.*

## The two versions

| | V1 cloud (`src/appagent_ui.py`) | V2 offline USB (`src/appagent_v2_ui.py` + `src/local_agent.py`) |
|---|---|---|
| Plan from | Cloud API (endpoint + key) | VLM on `127.0.0.1:8080` or local template |
| Network | needs internet | **never**: guard blocks non-localhost hosts |
| Phone | no | yes, via `adb` USB |
| Screenshot | `screencapture` (zero dependencies) | `screencapture` + numbered grid |
| Execution | step/all, editable plan | step/all, editable + reorderable plan |
| Logs | `logs/appagent-v1-*.log` | `logs/appagent-v2-*.log` + JSONL |

Shared (`src/agent_common.py`): screenshots, grounding grid, click/type/key
(pyautogui -> cliclick/osascript -> dry-run), logging. Everything optional except tkinter.

## Quick start (Catalina/Monterey)

```bash
python3 --version            # python.org 3.8.x recommended
python3 tools/check_env.py   # tells you what's missing
pip3 install -r requirements-v2.txt   # optionals pinned for 10.15

python3 src/appagent_ui.py       # V1 (needs APPAGENT_ENDPOINT + APPAGENT_API_KEY)
python3 src/appagent_v2_ui.py    # V2 (localhost + USB only)
python3 src/local_agent.py "open TextEdit" --dry   # V2 from terminal
bash tools/test_adb_vlm.sh       # adb devices + VLM test
```

VLM/USB details: `docs/setup-vlm-catalina.md` (currently in Italian).

## Build .app / .dmg / .pkg (on your Mac)

```bash
bash Build/crea-dmg.sh   # AppAgent-V1.app + AppAgent-V2.app -> AppAgent-1.0.0.dmg
bash Build/crea-pkg.sh   # -> AppAgent-1.0.0.pkg into /Applications
```

Ad-hoc signing (`codesign -s -`). Distribution without Gatekeeper warnings needs
a Developer ID + notarization (outside this repo).

## Structure

```
src/appagent_ui.py      V1 cloud UI
src/appagent_v2_ui.py   V2 offline UI
src/local_agent.py      V2 core: guard, planner, grounding, CLI
src/agent_common.py     shared screenshot/grounding/actions/log
tools/check_env.py      environment check
tools/test_adb_vlm.sh   adb + VLM test
docs/setup-vlm-catalina.md
docs/screenshot-v2-en.png
docs/screenshot-pagina-en.png
Build/crea-dmg.sh Build/crea-pkg.sh
```

## Monterey on Mac Pro 2013 (Trashcan): TIPS and WORKAROUNDS

Written for this Mac: **Mac Pro 2013 (MacPro6,1, Trashcan) — 6-core Xeon, 64 GB RAM, dual AMD FirePro D500 — running macOS Monterey (12.x)**, the last official macOS for this machine. Catalina is still supported: below are extra notes for Monterey.

- **Right Python**: install 64-bit Intel Python 3.11/3.12 from python.org (NOT system Python, NOT ARM builds). Test: `python3 -c "import tkinter; print('ok')"`.
- **Launch**: `python3 src/appagent_v2_ui.py` from Terminal. If the window stays blank, relaunch from Terminal to read the error.
- **Local AI on CPU**: the D500s don't accelerate models — everything runs on the 6-core CPU. With 64 GB keep browser + model open: use 7B models (`ollama pull qwen2.5-vl:7b`); the first answer is slow, that's normal.
- **Permissions**: on first launch allow Microphone/Full Disk Access in System Settings → Privacy & Security if requested.
- **WORKAROUND for `.command` files**: files from GitHub lose the exec bit → `chmod +x *.command` before double-clicking.

## License

MIT — (c) BoduareLabs. See `LICENSE`.










<p align="center">BoduareLabs ©</p>

## Linea base di pensiero — metodo "Ruoli, non contenitori" (2026-12-26)
Vedi `METODO-LINEA-BASE.md` nella root di questa repo (testo completo, 8 fasi).
Attivala con: "applica la linea base" / "brainstorming vero" / "non e' il massimo".
Regola: classifica prima i vincoli (H hard / E engineering / C convenzionale / I ignoto), separa i ruoli dai contenitori, prototipo minimo con soglia scritta prima. Ogni "impossibile" va datato: "impossibile con [strumenti] al [data]".
