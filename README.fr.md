🇬🇧 [English](README.md) · 🇮🇹 [Italiano](README.it.md) · 🇪🇸 [Español](README.es.md) · 🇫🇷 **Français** · 🇩🇪 [Deutsch](README.de.md)

# AppAgent Desktop UI (BoduareLabs)

![AppAgent V2 hors ligne USB](docs/screenshot-v2-fr.png)

UI bureau macOS pour agents qui utilisent l'ordinateur : **V1 cloud + V2 hors ligne USB**.
Signée par BoduareLabs. Fonctionne sur **Catalina (10.15)** et versions suivantes, Intel et Apple Silicon.

*Fenêtre V2 : état USB+VLM, objectif, plan éditable, vue numérotée, logs locaux (maquette fidèle au code tkinter).*

![AppAgent V2 en exécution : plan, vue numérotée et logs pendant l'ouverture de TextEdit](docs/demo-appagent-fr.gif)

*Exécution V2 : plan, vue numérotée et logs pendant l'ouverture de TextEdit.*

![Page de présentation](docs/screenshot-pagina-fr.png)

*Le tableau de bord de présentation du projet.*

## Les deux versions

| | V1 cloud (`src/appagent_ui.py`) | V2 hors ligne USB (`src/appagent_v2_ui.py` + `src/local_agent.py`) |
|---|---|---|
| Plan depuis | API cloud (endpoint + clé) | VLM sur `127.0.0.1:8080` ou modèle local |
| Réseau | internet requis | **jamais** : le guard bloque les hôtes non-localhost |
| Téléphone | non | oui, via `adb` USB |
| Capture | `screencapture` (zéro dépendance) | `screencapture` + grille numérotée |
| Exécution | étape/tout, plan éditable | étape/tout, plan éditable + réordonnable |
| Logs | `logs/appagent-v1-*.log` | `logs/appagent-v2-*.log` + JSONL |

Commun (`src/agent_common.py`) : captures, grille de grounding, clic/clavier
(pyautogui -> cliclick/osascript -> dry-run), logs. Tout optionnel sauf tkinter.

## Démarrage rapide (Catalina)

```bash
python3 --version            # python.org 3.8.x recommandé
python3 tools/check_env.py   # dit ce qui manque
pip3 install -r requirements-v2.txt   # optionnels épinglés pour 10.15

python3 src/appagent_ui.py       # V1 (nécessite APPAGENT_ENDPOINT + APPAGENT_API_KEY)
python3 src/appagent_v2_ui.py    # V2 (localhost + USB uniquement)
python3 src/local_agent.py "ouvre TextEdit" --dry   # V2 depuis le terminal
bash tools/test_adb_vlm.sh       # test adb devices + VLM
```

Détails VLM/USB : `docs/setup-vlm-catalina.md` (actuellement en italien).

## Compilation .app / .dmg / .pkg (sur votre Mac)

```bash
bash Build/crea-dmg.sh   # AppAgent-V1.app + AppAgent-V2.app -> AppAgent-1.0.0.dmg
bash Build/crea-pkg.sh   # -> AppAgent-1.0.0.pkg dans /Applications
```

Signature ad-hoc (`codesign -s -`). Pour distribuer sans alertes Gatekeeper, il faut
un Developer ID + notarisation (hors de ce repo).

## Structure

```
src/appagent_ui.py      UI V1 cloud
src/appagent_v2_ui.py   UI V2 hors ligne
src/local_agent.py      cœur V2 : guard, planner, grounding, CLI
src/agent_common.py     captures/grounding/actions/logs partagés
tools/check_env.py      vérification de l'environnement
tools/test_adb_vlm.sh   test adb + VLM
docs/setup-vlm-catalina.md
docs/screenshot-v2-fr.png
docs/screenshot-pagina-fr.png
Build/crea-dmg.sh Build/crea-pkg.sh
```

## Licence

MIT — (c) BoduareLabs. Voir `LICENSE`.










<p align="center">BoduareLabs ©</p>
