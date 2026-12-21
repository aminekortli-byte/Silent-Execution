import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from calculator import calculate
from simulator import Simulator

SCENARIOS = Path(__file__).parent / "scenarios"
SECRET = "77019"


class Panel(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("SIMULATION FICTIVE - Silent Execution")
        self.sim = None
        tk.Label(self, text="SIMULATION : aucune donnée réelle n'est lue ou modifiée",
                 bg="#8b0000", fg="white").pack(fill="x")
        bar = self._bar()
        for text, cmd in (("Charger scénario", self.load), ("Lire le profil", self.read),
                          ("Audit F01", self.audit), ("Exporter le journal", self.export)):
            ttk.Button(bar, text=text, command=cmd).pack(side="left", padx=3)
        self.profile_label = ttk.Label(self, text="Aucun scénario chargé", justify="left")
        self.profile_label.pack(anchor="w", padx=8)
        self.files = self._table(("ID", "Nom", "État"), 6)
        bar = self._bar()
        ttk.Button(bar, text="Bloquer", command=lambda: self.act("block")).pack(side="left", padx=3)
        ttk.Button(bar, text="Restaurer", command=lambda: self.act("restore")).pack(side="left", padx=3)
        self.counts = self._table(("Compteur", "Avant", "Après"), 5)
        self.journal = self._table(("timestamp", "action", "target_id",
                                    "previous_state", "new_state", "result"), 10, scrollbar=True)

    def _bar(self):
        bar = ttk.Frame(self)
        bar.pack(fill="x", padx=5, pady=4)
        return bar

    def _table(self, columns, height, scrollbar=False):
        parent = self
        if scrollbar:
            parent = ttk.Frame(self)
            parent.pack(fill="both", expand=True, padx=8, pady=3)
        table = ttk.Treeview(parent, columns=columns, show="headings", height=height)
        for c in columns:
            table.heading(c, text=c)
            table.column(c, width=210 if c == "timestamp" else 140)
        if scrollbar:
            scroll = ttk.Scrollbar(parent, orient="vertical", command=table.yview)
            table.configure(yscrollcommand=scroll.set)
            scroll.pack(side="right", fill="y")
            table.pack(side="left", fill="both", expand=True)
        else:
            table.pack(fill="both", expand=True, padx=8, pady=3)
        return table

    def load(self, path=None):
        path = path or filedialog.askopenfilename(
            parent=self, initialdir=SCENARIOS, filetypes=[("JSON", "*.json")])
        if not path:
            return False
        try:
            self.sim = Simulator.from_file(path)
        except (OSError, ValueError) as error:
            messagebox.showerror("Scénario invalide", str(error), parent=self)
            return False
        self.profile_label.config(text=f"Scénario : {Path(path).name}")
        self.refresh(self.sim.counters())
        return True

    def _ready(self):
        if self.sim is None:
            messagebox.showinfo("Simulation", "Chargez d'abord un scénario.", parent=self)
        return self.sim is not None

    def read(self):
        if not self._ready():
            return
        before = self.sim.counters()
        lines = [f"{cat} : {n} entrée(s) - {result}"
                 for cat, (n, result) in self.sim.read_profile().items()]
        self.profile_label.config(text="\n".join(lines))
        self.refresh(before)

    def act(self, action):
        if not self._ready():
            return
        if not self.files.selection():
            messagebox.showinfo("Simulation", "Sélectionnez un fichier.", parent=self)
            return
        before = self.sim.counters()
        getattr(self.sim, action)(self.files.selection()[0])
        self.refresh(before)

    def audit(self):
        """Charge F01 puis : bloquer, bloquer, restaurer (4 s entre chaque étape)."""
        if not self.load(SCENARIOS / "scenario_audit_f01.json"):
            return
        sim = self.sim

        def step(actions):
            if actions and self.sim is sim:
                before = sim.counters()
                getattr(sim, actions[0])("F01")
                self.refresh(before)
                self.after(4000, step, actions[1:])

        self.after(4000, step, ["block", "block", "restore"])

    def refresh(self, before):
        selected = self.files.selection()
        for table in (self.files, self.counts, self.journal):
            table.delete(*table.get_children())
        for file_id, f in self.sim.files.items():
            self.files.insert("", "end", iid=file_id, values=(file_id, f["name"], f["state"]))
        if selected and selected[0] in self.sim.files:
            self.files.selection_set(selected[0])
        for name, value in self.sim.counters().items():
            self.counts.insert("", "end", values=(name, before[name], value))
        for entry in self.sim.log:
            row = self.journal.insert("", "end", values=[v if v is not None else "-" for v in entry.values()])
            self.journal.see(row)

    def export(self):
        if not self._ready():
            return
        path = filedialog.asksaveasfilename(parent=self, initialdir=SCENARIOS.parent,
                                            defaultextension=".json",
                                            filetypes=[("JSON", "*.json"), ("Texte", "*.txt")])
        if not path:
            return
        target = Path(path).resolve()
        scenarios_dir = SCENARIOS.resolve()
        if scenarios_dir == target or scenarios_dir in target.parents:
            messagebox.showerror("Export refusé", "Impossible d'enregistrer dans scenarios/.", parent=self)
            return
        try:
            self.sim.export(path)
        except OSError as error:
            messagebox.showerror("Export impossible", str(error), parent=self)


class Calculator(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Calculatrice")
        self.panel = None
        self.expr = tk.StringVar()
        entry = ttk.Entry(self, textvariable=self.expr, justify="right", font=("Arial", 18))
        entry.grid(row=0, column=0, columnspan=4, sticky="ew", padx=5, pady=5)
        entry.bind("<Return>", lambda _: self.press("="))
        entry.focus()
        for i, key in enumerate("7 8 9 / 4 5 6 * 1 2 3 - 0 . = + C ( )".split()):
            ttk.Button(self, text=key, command=lambda k=key: self.press(k)).grid(
                row=1 + i // 4, column=i % 4, ipady=8, padx=2, pady=2)
        ttk.Button(self, text="Simulation", command=self.open_panel).grid(
            row=6, column=0, columnspan=4, sticky="ew", padx=5, pady=5)

    def press(self, key):
        if key == "C":
            self.expr.set("")
        elif key != "=":
            self.expr.set(("" if self.expr.get() == "Erreur" else self.expr.get()) + key)
        elif self.expr.get() == SECRET:
            self.expr.set("")
            self.open_panel()
        elif self.expr.get():
            self.expr.set(calculate(self.expr.get()))

    def open_panel(self):
        if self.panel is None or not self.panel.winfo_exists():
            self.panel = Panel(self)
        self.panel.deiconify()
        self.panel.lift()


if __name__ == "__main__":
    Calculator().mainloop()
