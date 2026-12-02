# Setup VLM locale + USB su Mac con Catalina (Intel)

Obiettivo: far girare la V2 **offline** — VLM su `127.0.0.1` + telefono via USB.
Niente cloud, niente rete esterna (`local_agent.enforce_offline()` blocca i
socket non-localhost per difesa in profondità).

## 1. Base

1. Xcode Command Line Tools: `xcode-select --install`
2. Python **python.org 3.8.x** (ultimo con installer e Tk Aqua per Catalina).
   Verifica: `python3 --version` e `python3 -c "import tkinter"`.
3. Dipendenze: `pip3 install -r requirements-v2.txt`
   - Pillow **opzionale** ma consigliato (vista numerata). Pinnato `9.5.0`
     (supporta py3.8 e macOS 10.15).
   - `opencv-python-headless==4.5.5.64` solo se serve (wheel macOS 10.15 Intel).
   - Niente opencv normale: trascina dipendenze GUI non presenti su Catalina.

## 2. ADB via USB

1. Scarica **Android platform-tools** (zip) dal sito Android, scompatta in
   `~/platform-tools`, aggiungi a PATH:
   `echo 'export PATH="$HOME/platform-tools:$PATH"' >> ~/.zshrc`
2. Sul telefono: Opzioni sviluppatore > **Debug USB** ON, collega il cavo.
3. Autorizza l'impronta RSA sul telefono.
4. Test: `adb devices` deve mostrare il device (`... device`, non `unauthorized`).
   Script pronto: `bash tools/test_adb_vlm.sh`.

## 3. VLM locale (llama.cpp, solo CPU su Catalina)

Su Catalina Intel niente Metal (richiede macOS 11+): build CPU.

```bash
git clone https://github.com/ggerganov/llama.cpp && cd llama.cpp
export CMAKE_OSX_DEPLOYMENT_TARGET=10.15
cmake -B build -DLLAMA_METAL=OFF && cmake --build build -j
```

Modello vision piccolo (onesto su Intel: lento, immagini a 512px):
es. `Qwen2-VL-2B-Instruct-Q4_K_M.gguf` da Hugging Face in `~/models/`.

```bash
./build/bin/llama-server -m ~/models/qwen2-vl-2b-q4.gguf \
  --port 8080 --host 127.0.0.1 -c 4096 --temp 0.2
```

Test: `curl http://127.0.0.1:8080/health` (oppure `/v1/models`).

## 4. Prova V2

```bash
python3 tools/check_env.py
python3 src/local_agent.py "apri TextEdit" --dry
python3 src/appagent_v2_ui.py
```

Se il VLM è troppo lento sul tuo Intel, usa `--no-vlm` (planner template)
oppure la V1 cloud per i piani e la V2 solo per l'esecuzione locale.
