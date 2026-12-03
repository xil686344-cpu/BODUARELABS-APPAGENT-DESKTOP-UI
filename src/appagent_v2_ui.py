#!/usr/bin/env python3
"""AppAgent Desktop UI — V2 offline USB. Tkinter + stdlib-first, Catalina-proof.

Guard solo-localhost+USB attivo all'avvio. Planner (template o VLM locale) ->
lista editabile -> grounding su screenshot numerata -> esegui passo/tutto.
"""
import json
import os
import sys
import threading

try:
    import tkinter as tk
    from tkinter import filedialog, messagebox, simpledialog
except ImportError:
    sys.exit("ERRORE: serve tkinter (su Catalina: python.org 3.8 + Tcl/Tk Aqua).")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import agent_common as C
import local_agent as L

APP_TITLE = "AppAgent Desktop — V2 offline USB (BoduareLabs)"


class App:
    def __init__(self, root):
        L.enforce_offline()
        self.root = root
        root.title(APP_TITLE + "  [OFFLINE]")
        self.plan, self.view, self.cells = [], None, []
        self.logfile = C.new_logfile("appagent-v2-ui")

        st = tk.Frame(root, bg="#1c2b1c")
        st.pack(fill="x")
        self.adb_l = tk.Label(st, text="USB: ?", bg="#1c2b1c", fg="white")
        self.adb_l.pack(side="left", padx=8, pady=4)
        self.vlm_l = tk.Label(st, text="VLM: ?", bg="#1c2b1c", fg="white")
        self.vlm_l.pack(side="left", padx=8)
        tk.Button(st, text="Ricontrolla", command=self.on_check).pack(side="right", padx=8)

        g = tk.Frame(root)
        g.pack(fill="x", padx=8, pady=6)
        tk.Label(g, text="Obiettivo").pack(side="left")
        self.goal = tk.Entry(g, width=60)
        self.goal.insert(0, "Apri TextEdit e scrivi Ciao offline")
        self.goal.pack(side="left", padx=6, fill="x", expand=True)

        btns = tk.Frame(root)
        btns.pack(fill="x", padx=8)
        for txt, cmd in [("1. Cattura numerata", self.on_view),
                         ("2a. Piano template", self.on_template),
                         ("2b. Piano da VLM locale", self.on_vlm),
                         ("Esegui passo", self.on_step),
                         ("Esegui tutto", self.on_all)]:
            tk.Button(btns, text=txt, command=cmd).pack(side="left", padx=3, pady=4)

        mid = tk.Frame(root)
        mid.pack(fill="both", expand=True, padx=8)
        self.img = tk.Label(mid, text="(vista numerata)")
        self.img.pack(side="left", padx=4)
        right = tk.Frame(mid)
        right.pack(side="left", fill="both", expand=True)
        tk.Label(right, text="Piano editabile (doppio click = modifica, Canc = elimina)").pack(anchor="w")
        self.list = tk.Listbox(right, height=12)
        self.list.pack(fill="both", expand=True)
        self.list.bind("<Double-Button-1>", self.on_edit)
        self.list.bind("<Delete>", lambda e: self.on_delete())
        er = tk.Frame(right)
        er.pack(fill="x")
        for txt, cmd in [("Su", lambda: self.move(-1)), ("Giu", lambda: self.move(1)),
                         ("Salva piano", self.on_save), ("Carica piano", self.on_load)]:
            tk.Button(er, text=txt, command=cmd).pack(side="left", padx=2, pady=2)

        tk.Label(root, text="Log locali").pack(anchor="w", padx=8)
        self.log = tk.Text(root, height=8)
        self.log.pack(fill="x", padx=8, pady=(0, 8))
        self.say("log: %s" % self.logfile)
        self.on_check()

    def say(self, msg):
        line = C.log_line(msg, self.logfile)
        self.log.insert("end", line + "\n")
        self.log.see("end")

    def refresh_plan(self):
        self.list.delete(0, "end")
        for i, s in enumerate(self.plan, 1):
            self.list.insert("end", C.step_label(i, s))

    def on_check(self):
        adb = L.check_adb()
        self.adb_l.configure(text="USB: " + adb["msg"])
        vlm = L.check_vlm()
        self.vlm_l.configure(text="VLM: " + vlm["msg"])
        self.say("check | adb=%s vlm=%s" % (adb, vlm))

    def on_view(self):
        try:
            self.view = L.build_view(logfile=self.logfile)
            self.cells = self.view["cells"]
            try:
                self.photo = tk.PhotoImage(file=self.view["view"])
                f = max(1, max(self.photo.width() // 520, self.photo.height() // 380))
                self.photo = self.photo.subsample(f, f)
                self.img.configure(image=self.photo, text="")
            except Exception:
                self.img.configure(text=self.view["view"])
            self.say("vista: %s (%d celle)" % (self.view["view"], len(self.cells)))
        except Exception as e:
            messagebox.showerror("Vista", str(e))

    def current_cells(self):
        if not self.cells:
            self.on_view()
        return self.cells

    def on_template(self):
        cells = self.current_cells()
        if not cells:
            return
        self.plan = L.plan_template(self.goal.get(), cells)
        self.refresh_plan()
        self.say("piano template: %d passi" % len(self.plan))

    def on_vlm(self):
        cells = self.current_cells()
        if not cells:
            return
        goal, size = self.goal.get(), self.view["size"]

        def work():
            try:
                steps = L.plan_vlm_local(goal, cells, size)
                self.plan = steps
                self.root.after(0, self.refresh_plan)
                self.root.after(0, lambda: self.say("piano VLM: %d passi" % len(steps)))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("VLM", str(e)))

        threading.Thread(target=work, daemon=True).start()
        self.say("richiesta al VLM locale...")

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

    def move(self, d):
        i = self.selected()
        j = (i + d) if i is not None else None
        if i is None or not (0 <= j < len(self.plan)):
            return
        self.plan[i], self.plan[j] = self.plan[j], self.plan[i]
        self.refresh_plan()
        self.list.selection_set(j)

    def on_save(self):
        dst = filedialog.asksaveasfilename(defaultextension=".json", initialfile="piano.json")
        if dst:
            with open(dst, "w", encoding="utf-8") as f:
                json.dump(self.plan, f, indent=2, ensure_ascii=False)
            self.say("piano salvato: %s" % dst)

    def on_load(self):
        src = filedialog.askopenfilename(filetypes=[("JSON", "*.json")])
        if src:
            with open(src, encoding="utf-8") as f:
                self.plan = json.load(f)
            self.refresh_plan()
            self.say("piano caricato: %s" % src)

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


if __name__ == "__main__":
    r = tk.Tk()
    r.geometry("900x680")
    App(r)
    r.mainloop()
