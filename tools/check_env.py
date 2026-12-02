#!/usr/bin/env python3
"""Controllo ambiente: Python, tkinter, dipendenze opzionali, adb, VLM locale."""
import shutil
import subprocess
import sys
import urllib.request


def check(name, fn):
    try:
        print("%-12s OK  %s" % (name, fn()))
    except Exception as e:
        print("%-12s MANCANTE  %s" % (name, e))


def main():
    print("== AppAgent env check ==")
    print("python", sys.version.split()[0])
    try:
        import tkinter
        print("tkinter      OK  %s" % tkinter.TkVersion)
    except ImportError as e:
        print("tkinter      MANCANTE  %s (su Catalina: python.org 3.8 + Tcl/Tk)" % e)
    try:
        import PIL
        print("Pillow       OK  %s (opzionale, serve per vista numerata)" % PIL.__version__)
    except ImportError:
        print("Pillow       MANCANTE  (opzionale: pip install 'Pillow==9.5.0')")
    try:
        import cv2
        print("opencv       OK  %s (opzionale headless)" % cv2.__version__)
    except ImportError:
        print("opencv       MANCANTE  (opzionale: pip install 'opencv-python-headless==4.5.5.64')")
    try:
        import pyautogui
        print("pyautogui    OK  (opzionale)")
    except ImportError:
        print("pyautogui    MANCANTE  (opzionale: pip install 'pyautogui==0.9.54')")
    r = subprocess.run(["screencapture", "-h"], capture_output=True)
    print("screencapture %s" % ("OK  (screenshot senza dipendenze)" if r.returncode in (0, 1) else "MANCANTE"))
    adb = shutil.which("adb")
    if adb:
        r = subprocess.run([adb, "devices"], capture_output=True, text=True, timeout=10)
        print("adb          OK\n%s" % r.stdout.strip())
    else:
        print("adb          MANCANTE  (platform-tools, vedi docs/setup-vlm-catalina.md)")
    for url in ("http://127.0.0.1:8080/health", "http://127.0.0.1:8080/v1/models"):
        try:
            with urllib.request.urlopen(url, timeout=4) as resp:
                print("VLM          OK  %s -> %s" % (url, resp.status))
                break
        except Exception:
            continue
    else:
        print("VLM          MANCANTE  (avvia llama-server su 127.0.0.1:8080)")


if __name__ == "__main__":
    main()
