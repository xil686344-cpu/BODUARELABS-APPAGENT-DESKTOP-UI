#!/usr/bin/env python3
"""V2 offline core: solo localhost + USB. Planner, grounding numerata, esecutore.

Nessuna chiamata di rete fuori da 127.0.0.1. `enforce_offline()` blocca i
socket verso host remoti (difesa in profondità: il codice non li usa comunque).
"""
import argparse
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import urllib.request

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agent_common as C

VLM_BASE = os.environ.get("APPAGENT_VLM", "http://127.0.0.1:8080")
GRID_N = int(os.environ.get("APPAGENT_GRID", "8"))


def assert_local_url(url):
    from urllib.parse import urlparse

    host = (urlparse(url).hostname or "").lower()
    if host not in ("127.0.0.1", "localhost", "::1"):
        raise RuntimeError("BLOCCATO (offline): host non locale: %s" % host)


def enforce_offline():
    """Rifiuta socket TCP verso host non-localhost. Solo difesa: non cambia il flusso."""
    real_connect = socket.socket.connect

    def guarded(self, address):
        host = address[0] if isinstance(address, (tuple, list)) else str(address)
        if host not in ("127.0.0.1", "localhost", "::1"):
            raise RuntimeError("BLOCCATO (offline): connessione a %s" % (host,))
        return real_connect(self, address)

    socket.socket.connect = guarded


def check_adb():
    adb = shutil.which("adb")
    if not adb:
        return {"ok": False, "msg": "adb non trovato (installa Android platform-tools, vedi docs/)"}
    try:
        r = subprocess.run([adb, "devices"], capture_output=True, text=True, timeout=10)
        lines = [l for l in r.stdout.splitlines()[1:] if l.strip() and "device" in l]
        return {"ok": True, "devices": len(lines),
                "msg": "%d dispositivo/i USB" % len(lines)}
    except Exception as e:
        return {"ok": False, "msg": "adb errore: %s" % e}


def check_vlm(base=VLM_BASE):
    assert_local_url(base)
    for path in ("/health", "/v1/models"):
        try:
            with urllib.request.urlopen(base + path, timeout=5) as r:
                if r.status < 400:
                    return {"ok": True, "msg": "VLM locale ok (%s)" % path}
        except Exception:
            continue
    return {"ok": False, "msg": "VLM non raggiungibile su %s (avvia llama-server, vedi docs/)" % base}


def build_view(grid_n=GRID_N, logfile=None):
    """Screenshot + overlay numerata. Ritorna dict {shot, view, cells}."""
    shot = C.take_screenshot()
    W, H = C.image_size(shot)
    view = os.path.join(tempfile.gettempdir(), "appagent_numbered.png")
    try:
        C.numbered_overlay(shot, view, grid_n)
    except RuntimeError as e:
        raise RuntimeError("%s (installa Pillow: pip install Pillow)" % e)
    cells = C.grid_cells(W, H, grid_n)
    C.log_line("vista numerata: %dx%d celle %d (%dx%d)" % (grid_n, grid_n, len(cells), W, H), logfile)
    return {"shot": shot, "view": view, "cells": cells, "size": [W, H]}


def plan_template(goal, cells):
    """Planner locale deterministico (fallback se il VLM non risponde)."""
    cx = sum(c["x"] for c in cells) // len(cells)
    cy = sum(c["y"] for c in cells) // len(cells)
    return [
        {"action": "click", "x": cx, "y": cy},
        {"action": "type", "text": goal},
        {"action": "key", "key": "enter"},
    ]


def plan_vlm_local(goal, cells, size, base=VLM_BASE, timeout=120):
    """Chiede il piano al VLM su localhost. Ritorna lista passi o solleva."""
    assert_local_url(base)
    cell_txt = "\n".join("id=%d x=%d y=%d" % (c["id"], c["x"], c["y"]) for c in cells)
    prompt = ("Obiettivo: %s\nSchermo %dx%d, celle numerate:\n%s\n"
              "Rispondi SOLO con JSON: [{\"action\":\"click\",\"x\":..,\"y\":..}, ...]. "
              "Azioni ammesse: click, type {text}, key {key}, wait {seconds}." % (goal, size[0], size[1], cell_txt))
    body = json.dumps({"prompt": prompt, "n_predict": 512}).encode()
    last_err = "?"
    for path in ("/completion", "/v1/chat/completions"):
        req = urllib.request.Request(base + path, data=body,
                                     headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                data = json.loads(r.read().decode("utf-8", "replace"))
            txt = data.get("content", "") or ""
            if not txt and isinstance(data.get("choices"), list):
                txt = data["choices"][0].get("message", {}).get("content", "")
            m = re.search(r"\[.*\]", txt, re.S)
            if not m:
                last_err = "risposta VLM senza JSON"
                continue
            steps = json.loads(m.group(0))
            if isinstance(steps, list) and steps:
                return steps
            last_err = "JSON vuoto"
        except Exception as e:
            last_err = str(e)
    raise RuntimeError("VLM locale: %s" % last_err)


def run_plan(steps, logfile=None, dry=False, stop_on_error=True):
    results = []
    for i, s in enumerate(steps, 1):
        if dry:
            r = "DRY %s" % C.step_label(i, s)
            C.log_line(r, logfile)
        else:
            try:
                r = C.run_step(s, logfile)
            except Exception as e:
                r = "ERRORE passo %d: %s" % (i, e)
                C.log_line(r, logfile)
                if stop_on_error:
                    results.append(r)
                    break
        results.append(r)
    return results


def main(argv=None):
    ap = argparse.ArgumentParser(prog="local_agent",
                                 description="AppAgent V2 offline (solo localhost + USB)")
    ap.add_argument("goal", help="obiettivo in linguaggio naturale")
    ap.add_argument("--cells", type=int, default=GRID_N)
    ap.add_argument("--dry", action="store_true", help="stampa i passi senza eseguirli")
    ap.add_argument("--no-vlm", action="store_true", help="usa planner template, non il VLM")
    ap.add_argument("--out", default=None, help="file JSON dove salvare il piano")
    a = ap.parse_args(argv)
    enforce_offline()
    logfile = C.new_logfile("appagent-v2")
    C.log_line("goal: %s" % a.goal, logfile)
    C.log_line(str(check_adb()), logfile)
    view = build_view(a.cells, logfile)
    steps = plan_template(a.goal, view["cells"])
    if not a.no_vlm:
        try:
            steps = plan_vlm_local(a.goal, view["cells"], view["size"])
            C.log_line("piano dal VLM locale: %d passi" % len(steps), logfile)
        except Exception as e:
            C.log_line("VLM non usato (%s), fallback template" % e, logfile)
    if a.out:
        with open(a.out, "w", encoding="utf-8") as f:
            json.dump(steps, f, indent=2, ensure_ascii=False)
        C.log_line("piano salvato: %s" % a.out, logfile)
    for i, s in enumerate(steps, 1):
        C.log_line(C.step_label(i, s), logfile)
    if not a.dry:
        run_plan(steps, logfile)
    print("vista: %s | log: %s" % (view["view"], logfile))


if __name__ == "__main__":
    main()
