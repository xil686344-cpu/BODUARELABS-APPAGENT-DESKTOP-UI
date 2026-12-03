# Approccio on-device: cosa gira dove (per non sprecare tempo)

## Controllo telefono (senza root, senza PC)
- `AccessibilityService` + `dispatchGesture` (tap/swipe) + `ACTION_SET_TEXT`.
  Da API 24. Screenshot integrato `takeScreenshot()` da API 30: niente consensi
  extra, niente MediaProjection. Sotto API 30 lo screenshot manca -> o aggiorna
  il telefono o implementa MediaProjection (permesso a ogni avvio).
- Play Store: le policy vietano Accessibility per automazione generica. Questa
  app nasce per uso interno/ditta (sideload APK), NON per il Play Store.

## Cervello: tre livelli, dal più semplice al più autonomo
1. **Template locale** (già implementato): tap centro + type goal + enter.
2. **VLM via HTTP** (già implementato il client): punta a un server che parla
   `/completion` stile llama.cpp. Due opzioni:
   - cloud (come V1 desktop): semplice, ma rete esterna;
   - **llama-server in Termux sullo stesso telefono** (`127.0.0.1:8080`):
     offline vero, stesso protocollo del Desktop V2.
3. **On-device nativo** (futuro): llama.cpp come libreria Android oppure
   MediaPipe LLM Inference (.task). Richiede JNI/GPU delegate e modelli
   1–3B quantizzati (~1–2 GB). La Vision serve per il grounding: in alternativa
   si resta sul nostro schema a celle numerate (il VLM sceglie `id`, non x,y).

## Perché NON root / NON adb-da-PC / NON DeviceOwner
- Root: invalida garanzia/SafetyNet, ogni modello diverso.
- adb da PC: è il Desktop V2, non "direttamente su Android".
- DeviceOwner (QR provisioning): potente ma cancella il telefono al setup.
  Accessibility resta il miglior compromesso per la ditta.
