#!/usr/bin/env python3
"""AppAgent Desktop UI — V1 cloud. Tkinter + stdlib-first, Catalina-proof.

Flusso: obiettivo -> screenshot (screencapture) -> POST cloud VLM -> piano
editabile -> esegui passo/tutto. Log locali.
"""
import base64
import json
import os
import sys
import threading
import urllib.request

try:
    import tkinter as tk
    from tkinter import filedialog, messagebox, simpledialog
except ImportError:
    sys.exit("ERRORE: serve tkinter (su Catalina: python.org 3.8 + Tcl/Tk Aqua).")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agent_common as C

APP_TITLE = "AppAgent Desktop — V1 cloud (BoduareLabs)"


def post_cloud(endpoint, api_key, model, goal, image_path):
    with open(image_path, "rb") as f:
        img_b64 = base64.b64encode(f.read()).decode("ascii")
    payload = {"model": model, "goal": goal, "image_b64": img_b64}
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json",
                 "Authorization": "Bearer " + api_key},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=120) as r:
        data = json.loads(r.read().decode("utf-8"))
    steps = data.get("steps") or data.get("plan") or []
    if isinstance(steps, str):
        steps = json.loads(steps)
    norm = []
    for s in steps:
        if not isinstance(s, dict):
            continue
        norm.append({"action": s.get("action", "click"),
                     "x": s.get("x", 0), "y": s.get("y", 0),
                     "text": s.get("text", ""), "key": s.get("key", "enter"),
                     "seconds": s.get("seconds", 1)})
    return norm


class App:
    def __init__(self, root):
        self.root = root
        root.title(APP_TITLE)
        self.plan, self.shot = [], None
        self.logfile = C.new_logfile("appagent-v1")

        top = tk.Frame(root)
        top.pack(fill="x", padx=8, pady=6)
        tk.Label(top, text="Endpoint cloud").grid(row=0, column=0, sticky="w")
        self.endpoint = tk.Entry(top, width=46)
        self.endpoint.insert(0, os.environ.get("APPAGENT_ENDPOINT", "https://"))
        self.endpoint.grid(row=0, column=1, sticky="ew")
        tk.Label(top, text="API key").grid(row=1, column=0, sticky="w")
        self.apikey = tk.Entry(top, width=46, show="*")
        self.apikey.insert(0, os.environ.get("APPAGENT_API_KEY", ""))
        self.apikey.grid(row=1, column=1, sticky="ew")
        tk.Label(top, text="Modello").grid(row=2, column=0, sticky="w")
        self.model = tk.Entry(top, width=46)
        self.model.insert(0, os.environ.get("APPAGENT_MODEL", "appagent-cloud-1"))
        self.model.grid(row=2, column=1, sticky="ew")
        tk.Label(top, text="Obiettivo").grid(row=3, column=0, sticky="w")
        self.goal = tk.Entry(top, width=46)
        self.goal.insert(0, "Apri TextEdit e scrivi Ciao da AppAgent")
        self.goal.grid(row=3, column=1, sticky="ew")
        top.columnconfigure(1, weight=1)

        btns = tk.Frame(root)
        btns.pack(fill="x", padx=8)
        for txt, cmd in [("1. Cattura", self.on_shot),
                         ("2. Piano dal cloud", self.on_plan),
                         ("Esegui passo", self.on_step),
                         ("Esegui tutto", self.on_all),
                         ("Salva log", self.on_savelog)]:
            tk.Button(btns, text=txt, command=cmd).pack(side="left", padx=3, pady=4)

        mid = tk.Frame(root)
        mid.pack(fill="both", expand=True, padx=8)
        self.img = tk.Label(mid, text="(screenshot)")
        self.img.pack(side="left", padx=4)
        right = tk.Frame(mid)
        right.pack(side="left", fill="both", expand=True)
        tk.Label(right, text="Piano (doppio click = modifica, Canc = elimina)").pack(anchor="w")
        self.list = tk.Listbox(right, height=12)
        self.list.pack(fill="both", expand=True)
        self.list.bind("<Double-Button-1>", self.on_edit)
        self.list.bind("<Delete>", lambda e: self.on_delete())

        tk.Label(root, text="Log").pack(anchor="w", padx=8)
        self.log = tk.Text(root, height=8)
        self.log.pack(fill="x", padx=8, pady=(0, 8))
        self.say("log: %s" % self.logfile)

    def say(self, msg):
        line = C.log_line(msg, self.logfile)
        self.log.insert("end", line + "\n")
        self.log.see("end")

    def refresh_plan(self):
        self.list.delete(0, "end")
        for i, s in enumerate(self.plan, 1):
            self.list.insert("end", C.step_label(i, s))

    def on_shot(self):
        try:
            self.shot = C.take_screenshot()
            try:
                self.photo = tk.PhotoImage(file=self.shot)
                w, h = self.photo.width(), self.photo.height()
                f = max(1, max(w // 560, h // 360))
                self.photo = self.photo.subsample(f, f)
                self.img.configure(image=self.photo, text="")
            except Exception:
                self.img.configure(text=self.shot)
            self.say("screenshot: %s" % self.shot)
        except Exception as e:
            messagebox.showerror("Screenshot", str(e))

    def on_plan(self):
        if not self.shot:
            self.on_shot()
        ep, key = self.endpoint.get().strip(), self.apikey.get().strip()
        model, goal = self.model.get().strip(), self.goal.get()
        if not ep.startswith("http") or not key:
            messagebox.showwarning("Cloud", "Endpoint + API key obbligatori (o env APPAGENT_ENDPOINT/APPAGENT_API_KEY).")
            return

        def work():
            try:
                steps = post_cloud(ep, key, model, goal, self.shot)
                self.plan = steps
                self.root.after(0, self.refresh_plan)
                self.root.after(0, lambda: self.say("piano cloud: %d passi" % len(steps)))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Cloud", "POST fallita: %s" % e))

        threading.Thread(target=work, daemon=True).start()
        self.say("richiesta cloud inviata...")

    def selected(self):
        s = self.list.curselection()
        return s[0] if s else None

    def on_edit(self, _ev=None):
        i = self.selected()
        if i is None:
            return
        cur = json.dumps(self.plan[i], ensure_ascii=False)
        nxt = simpledialog.askstring("Modifica passo", "JSON passo:", initialvalue=cur)
        if nxt:
            try:
                self.plan[i] = json.loads(nxt)
                self.refresh_plan()
            except Exception as e:
                messagebox.showerror("JSON", str(e))

    def on_delete(self):
        i = self.selected()
        if i is not None:
            del self.plan[i]
            self.refresh_plan()

    def on_step(self):
        i = self.selected()
        if i is None:
            messagebox.showinfo("Esegui", "Seleziona un passo.")
            return
        self.say(C.run_step(self.plan[i], self.logfile))

    def on_all(self):
        def work():
            for s in list(self.plan):
                self.root.after(0, lambda r=C.run_step(s, self.logfile): self.say(r))
                import time as _t
                _t.sleep(0.6)

        threading.Thread(target=work, daemon=True).start()

    def on_savelog(self):
        dst = filedialog.asksaveasfilename(defaultextension=".log",
                                           initialfile=os.path.basename(self.logfile))
        if dst:
            try:
                with open(self.logfile, encoding="utf-8") as f, open(dst, "w", encoding="utf-8") as o:
                    o.write(f.read())
                self.say("log salvato: %s" % dst)
            except OSError as e:
                messagebox.showerror("Log", str(e))


if __name__ == "__main__":
    r = tk.Tk()
    r.geometry("860x640")
    App(r)
    r.mainloop()
