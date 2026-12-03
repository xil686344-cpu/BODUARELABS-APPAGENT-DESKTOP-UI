# AppAgent Android (BoduareLabs) — agente direttamente sul telefono

Binario parallelo al Desktop UI: stesso protocollo (goal → screenshot numerata →
piano JSON → esegui), ma tutto avviene **sul telefono**, senza PC né adb.

## Come controlla il telefono (senza root)

- `AgentService` (AccessibilityService): `dispatchGesture` per tap/swipe,
  `ACTION_SET_TEXT` per scrivere, `takeScreenshot()` (API 30+) per catturare.
  L'utente abilita il servizio una volta in Impostazioni > Accessibilità.
- Niente root, niente adb. Funziona con qualsiasi app.

## Come pianifica

- V1: planner template locale + endpoint VLM configurabile (cloud oppure
  `llama-server` in Termux sullo stesso telefono → `http://127.0.0.1:8080`).
- Stesso formato passi del Desktop V2: `click {x,y}`, `type {text}`,
  `key {enter}`, `wait {seconds}`.

## Requisiti

- Android 11+ per gli screenshot senza permessi extra (`takeScreenshot`),
  minSdk 29 (su 10–10.x lo screenshot non è disponibile: messaggio chiaro in app).
- Android Studio per compilare. Zero dipendenze esterne: solo SDK Android.

## Struttura

```
app/src/main/java/com/boduarelabs/appagent/
  MainActivity.kt   UI: goal, piano editabile, anteprima, log
  AgentService.kt   AccessibilityService: tap/swipe/testo/screenshot
  Grounding.kt      overlay griglia numerata + celle
  Planner.kt        template + client VLM (localhost o cloud)
  Executor.kt       esegue i passi con log
```

## Stato

Scheletro funzionante v0.1: tap, swipe, scrittura, screenshot numerato,
piano da template o VLM, esegui passo/tutto. Mancano (prossimi passi):
MediaProjection per Android 10, modelli on-device (llama.cpp/MediaPipe),
libreria loop stile Songen.
