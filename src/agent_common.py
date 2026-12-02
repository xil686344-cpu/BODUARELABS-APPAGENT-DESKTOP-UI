"""Funzioni comuni V1/V2. Solo stdlib a runtime; Pillow/OpenCV/pyautogui opzionali."""
import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime

BASE = os.path.dirname(os.path.abspath(__file__))
LOGDIR = os.path.normpath(os.path.join(BASE, "..", "logs"))


def ensure_logdir():
    os.makedirs(LOGDIR, exist_ok=True)
    return LOGDIR


def new_logfile(prefix="appagent"):
    ensure_logdir()
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    return os.path.join(LOGDIR, "%s-%s.log" % (prefix, ts))


def log_line(msg, logfile=None):
    line = "[%s] %s" % (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), msg)
    print(line, flush=True)
    if logfile:
        try:
            with open(logfile, "a", encoding="utf-8") as f:
                f.write(line + "\n")
        except OSError:
            pass
    return line


def take_screenshot(path=None):
    """Catalina-proof: prima `screencapture` di sistema, poi mss/Pillow se presenti."""
    if path is None:
        path = os.path.join(tempfile.gettempdir(), "appagent_shot.png")
    if sys.platform == "darwin":
        r = subprocess.run(["screencapture", "-x", path], capture_output=True)
        if r.returncode == 0 and os.path.exists(path):
            return path
    try:
        import mss  # opzionale

        with mss.mss() as sct:
            sct.shot(output=path)
            return path
    except Exception:
        pass
    try:
        from PIL import ImageGrab  # opzionale

        ImageGrab.grab().save(path)
        return path
    except Exception as e:
        raise RuntimeError("screenshot fallito (manca screencapture/mss/Pillow): %s" % e)


def image_size(path):
    try:
        from PIL import Image  # opzionale

        with Image.open(path) as im:
            return im.size
    except ImportError:
        pass
    try:
        import cv2  # opzionale headless

        im = cv2.imread(path)
        h, w = im.shape[:2]
        return (w, h)
    except ImportError:
        pass
    raise RuntimeError("serve Pillow oppure opencv-python-headless per leggere le dimensioni")


def grid_cells(img_w, img_h, n=8):
    cells, cid = [], 1
    cw, ch = img_w / n, img_h / n
    for r in range(n):
        for c in range(n):
            cells.append({
                "id": cid,
                "x": int((c + 0.5) * cw),
                "y": int((r + 0.5) * ch),
                "box": [int(c * cw), int(r * ch), int((c + 1) * cw), int((r + 1) * ch)],
            })
            cid += 1
    return cells


def numbered_overlay(src, dst, n=8):
    """Disegna griglia numerata. Ritorna (dst, cells). Richiede Pillow o OpenCV."""
    try:
        from PIL import Image, ImageDraw  # opzionale

        im = Image.open(src).convert("RGB")
        W, H = im.size
        d = ImageDraw.Draw(im)
        for cell in grid_cells(W, H, n):
            x0, y0, x1, y1 = cell["box"]
            d.rectangle([x0, y0, x1, y1], outline=(255, 0, 0))
            d.text((x0 + 4, y0 + 2), str(cell["id"]), fill=(255, 0, 0))
        im.save(dst)
        return dst, grid_cells(W, H, n)
    except ImportError:
        pass
    try:
        import cv2  # opzionale headless

        im = cv2.imread(src)
        H, W = im.shape[:2]
        for cell in grid_cells(W, H, n):
            x0, y0, x1, y1 = cell["box"]
            cv2.rectangle(im, (x0, y0), (x1, y1), (0, 0, 255), 1)
            cv2.putText(im, str(cell["id"]), (x0 + 4, y0 + 14),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 1)
        cv2.imwrite(dst, im)
        return dst, grid_cells(W, H, n)
    except ImportError:
        pass
    raise RuntimeError("numbered_overlay richiede Pillow oppure opencv-python-headless")


def do_click(x, y):
    try:
        import pyautogui  # opzionale

        pyautogui.click(int(x), int(y))
        return "click(%s,%s) via pyautogui" % (x, y)
    except Exception:
        pass
    if sys.platform == "darwin":
        try:
            subprocess.run(["cliclick", "c:%s,%s" % (x, y)], check=True, capture_output=True)
            return "click(%s,%s) via cliclick" % (x, y)
        except Exception:
            pass
    return "DRY-RUN click(%s,%s) (nessun backend: installa pyautogui o cliclick)" % (x, y)


def do_type(text):
    try:
        import pyautogui  # opzionale

        pyautogui.typewrite(text)
        return "type(%dch) via pyautogui" % len(text)
    except Exception:
        pass
    if sys.platform == "darwin":
        safe = text.replace("\\", "\\\\").replace('"', '\\"')
        try:
            subprocess.run(["osascript", "-e",
                            'tell application "System Events" to keystroke "%s"' % safe],
                           check=True, capture_output=True)
            return "type(%dch) via osascript" % len(text)
        except Exception:
            pass
    return "DRY-RUN type(%dch)" % len(text)


def do_key(key="enter"):
    try:
        import pyautogui  # opzionale

        pyautogui.press(key)
        return "key(%s) via pyautogui" % key
    except Exception:
        pass
    return "DRY-RUN key(%s)" % key


def run_step(step, logfile=None):
    a = (step or {}).get("action", "")
    if a == "click":
        res = do_click(step.get("x", 0), step.get("y", 0))
    elif a == "type":
        res = do_type(step.get("text", ""))
    elif a == "key":
        res = do_key(step.get("key", "enter"))
    elif a == "wait":
        time.sleep(float(step.get("seconds", 1)))
        res = "wait(%ss)" % step.get("seconds", 1)
    else:
        res = "azione sconosciuta: %r" % (a,)
    log_line(res, logfile)
    return res


def step_label(i, step):
    a = (step or {}).get("action", "?")
    if a == "click":
        return "%d. click x=%s y=%s" % (i, step.get("x"), step.get("y"))
    if a == "type":
        return "%d. type %r" % (i, step.get("text", "")[:60])
    if a == "key":
        return "%d. key %s" % (i, step.get("key", "enter"))
    if a == "wait":
        return "%d. wait %ss" % (i, step.get("seconds", 1))
    return "%d. %s" % (i, json.dumps(step)[:80])
