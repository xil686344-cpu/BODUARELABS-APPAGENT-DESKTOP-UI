🇬🇧 [English](README.md) · 🇮🇹 [Italiano](README.it.md) · 🇪🇸 [Español](README.es.md) · 🇫🇷 [Français](README.fr.md) · 🇩🇪 **Deutsch**

# AppAgent Desktop UI (BoduareLabs)

![AppAgent V2 offline USB](docs/screenshot-v2-de.png)

macOS-Desktop-UI für Agenten, die den Computer benutzen: **V1 Cloud + V2 offline USB**.
BoduareLabs ©. Läuft ab **Catalina (10.15)** — inkl. **Monterey (12)** auf Mac Pro 2013 (Trashcan), Intel und Apple Silicon.

*V2-Fenster: USB+VLM-Status, Ziel, editierbarer Plan, nummerierte Ansicht, lokale Logs (Mockup nah am tkinter-Code).*

![AppAgent V2 bei der Arbeit: Plan, nummerierte Ansicht und Logs beim Öffnen von TextEdit](docs/demo-appagent-de.gif)

*V2-Lauf: Plan, nummerierte Ansicht und Logs beim Öffnen von TextEdit.*

![Präsentationsseite](docs/screenshot-pagina-de.png)

*Das Präsentations-Dashboard des Projekts.*

## Die zwei Versionen

| | V1 Cloud (`src/appagent_ui.py`) | V2 offline USB (`src/appagent_v2_ui.py` + `src/local_agent.py`) |
|---|---|---|
| Plan von | Cloud-API (Endpoint + Key) | VLM auf `127.0.0.1:8080` oder lokale Vorlage |
| Netz | Internet nötig | **nie**: Guard blockt Nicht-localhost-Hosts |
| Telefon | nein | ja, via `adb` USB |
| Screenshot | `screencapture` (null Abhängigkeiten) | `screencapture` + nummeriertes Raster |
| Ausführung | Schritt/alles, editierbarer Plan | Schritt/alles, editierbar + umsortierbar |
| Logs | `logs/appagent-v1-*.log` | `logs/appagent-v2-*.log` + JSONL |

Gemeinsam (`src/agent_common.py`): Screenshots, Grounding-Raster, Klick/Tasten
(pyautogui -> cliclick/osascript -> dry-run), Logs. Alles optional außer tkinter.

## Schnellstart (Catalina/Monterey)

```bash
python3 --version            # python.org 3.8.x empfohlen
python3 tools/check_env.py   # sagt, was fehlt
pip3 install -r requirements-v2.txt   # Optionale, für 10.15 gepinnt

python3 src/appagent_ui.py       # V1 (braucht APPAGENT_ENDPOINT + APPAGENT_API_KEY)
python3 src/appagent_v2_ui.py    # V2 (nur localhost + USB)
python3 src/local_agent.py "öffne TextEdit" --dry   # V2 aus dem Terminal
bash tools/test_adb_vlm.sh       # adb-devices- + VLM-Test
```

VLM/USB-Details: `docs/setup-vlm-catalina.md` (derzeit auf Italienisch).

## Build .app / .dmg / .pkg (auf deinem Mac)

```bash
bash Build/crea-dmg.sh   # AppAgent-V1.app + AppAgent-V2.app -> AppAgent-1.0.0.dmg
bash Build/crea-pkg.sh   # -> AppAgent-1.0.0.pkg in /Applications
```

Ad-hoc-Signatur (`codesign -s -`). Für Verteilung ohne Gatekeeper-Warnungen braucht es
Developer ID + Notarisierung (außerhalb dieses Repos).

## Struktur

```
src/appagent_ui.py      V1-Cloud-UI
src/appagent_v2_ui.py   V2-Offline-UI
src/local_agent.py      V2-Kern: Guard, Planner, Grounding, CLI
src/agent_common.py     gemeinsame Screenshots/Grounding/Aktionen/Logs
tools/check_env.py      Umgebungscheck
tools/test_adb_vlm.sh   adb- + VLM-Test
docs/setup-vlm-catalina.md
docs/screenshot-v2-de.png
docs/screenshot-pagina-de.png
Build/crea-dmg.sh Build/crea-pkg.sh
```

## Monterey auf Mac Pro 2013 (Trashcan): TIPPS und WORKAROUNDS

Gedacht für diesen Mac: **Mac Pro 2013 (MacPro6,1, Trashcan) — 6-Kern-Xeon, 64 GB RAM, doppelte AMD FirePro D500 — mit macOS Monterey (12.x)**, dem letzten offiziellen macOS für dieses Gerät. Catalina wird weiterhin unterstützt: unten zusätzliche Hinweise für Monterey.

- **Richtiges Python**: 64-Bit-Intel-Python 3.11/3.12 von python.org installieren (WEDER System-Python NOCH ARM-Builds). Test: `python3 -c "import tkinter; print('ok')"`.
- **Start**: `python3 src/appagent_v2_ui.py` im Terminal. Bleibt das Fenster weiß, im Terminal neu starten, um den Fehler zu lesen.
- **Lokale KI auf CPU**: Die D500 beschleunigen keine Modelle — alles läuft auf der 6-Kern-CPU. Mit 64 GB bleiben Browser + Modell offen: 7B-Modelle (`ollama pull qwen2.5-vl:7b`); die erste Antwort ist langsam, das ist normal.
- **Rechte**: Beim ersten Start ggf. Mikrofon/Vollzugriff in Systemeinstellungen → Datenschutz & Sicherheit erlauben.
- **WORKAROUND für `.command`**: GitHub-Dateien verlieren das Ausführungsrecht → `chmod +x *.command` vor dem Doppelklick.

## Lizenz

MIT — (c) BoduareLabs. Siehe `LICENSE`.










<p align="center">BoduareLabs ©</p>
