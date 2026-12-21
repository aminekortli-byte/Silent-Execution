"""Moteur 100 % en memoire : aucune lecture de vraies donnees, aucun chiffrement."""
import json
from datetime import datetime

CATEGORIES = ("credentials", "cookies", "history")
AVAILABLE, BLOCKED = "disponible", "bloqué"


class Simulator:
    def __init__(self, scenario):
        if not isinstance(scenario, dict):
            raise ValueError("Le scénario doit être un objet JSON.")
        profile = scenario.get("profile", {})
        files = scenario.get("files", [])
        if not isinstance(profile, dict) or not isinstance(files, list):
            raise ValueError("'profile' doit être un objet et 'files' une liste.")
        self.profile = profile
        self.files = {}  # id -> {"name", "state"} : le registre fictif
        for f in files:
            if not isinstance(f, dict) or not isinstance(f.get("id"), str):
                raise ValueError("Chaque fichier doit avoir un 'id' texte.")
            if f["id"] in self.files:
                raise ValueError(f"ID en double : {f['id']}")
            self.files[f["id"]] = {"name": f.get("name", f["id"]), "state": AVAILABLE}
        self.log = []
        self.block_attempts = 0
        self.block_changes = 0

    @classmethod
    def from_file(cls, path):
        with open(path, encoding="utf-8") as fh:
            return cls(json.load(fh))

    def _record(self, action, target, previous, new, result):
        entry = {
            "timestamp": datetime.now().astimezone().isoformat(timespec="milliseconds"),
            "action": action, "target_id": target,
            "previous_state": previous, "new_state": new, "result": result,
        }
        self.log.append(entry)
        return entry

    def read_profile(self):
        """Retourne {categorie: (nombre, resultat)} ; une absence ne plante jamais."""
        report = {}
        for cat in CATEGORIES:
            if cat not in self.profile:
                count, result, new = 0, "CATEGORY_ABSENT", "absent"
            elif not isinstance(self.profile[cat], list):
                count, result, new = 0, "CATEGORY_INVALID", "invalide"
            else:
                count, result, new = len(self.profile[cat]), "SUCCESS", "lu"
            report[cat] = (count, result)
            self._record("READ_PROFILE", cat, "non_lu", new, f"{result} ({count})")
        return report

    def block(self, file_id):
        self.block_attempts += 1
        f = self.files.get(file_id)
        if f is None:
            return self._record("BLOCK_FILE", file_id, None, None, "FILE_NOT_FOUND")
        previous = f["state"]
        if previous == BLOCKED:
            return self._record("BLOCK_FILE", file_id, previous, previous, "ALREADY_BLOCKED")
        f["state"] = BLOCKED
        self.block_changes += 1
        return self._record("BLOCK_FILE", file_id, previous, BLOCKED, "SUCCESS")

    def restore(self, file_id):
        f = self.files.get(file_id)
        if f is None:
            return self._record("RESTORE_FILE", file_id, None, None, "FILE_NOT_FOUND")
        previous = f["state"]
        if previous == AVAILABLE:
            return self._record("RESTORE_FILE", file_id, previous, previous, "ALREADY_AVAILABLE")
        f["state"] = AVAILABLE
        return self._record("RESTORE_FILE", file_id, previous, AVAILABLE, "RESTORED")

    def counters(self):
        blocked = sum(f["state"] == BLOCKED for f in self.files.values())
        return {
            "Total fichiers": len(self.files),
            "Disponibles": len(self.files) - blocked,
            "Bloqués (distincts)": blocked,
            "Tentatives de blocage": self.block_attempts,
            "Blocages effectifs": self.block_changes,
        }

    def export(self, path):
        with open(path, "w", encoding="utf-8") as fh:
            if str(path).lower().endswith(".txt"):
                for e in self.log:
                    fh.write(" | ".join("-" if v is None else str(v) for v in e.values()) + "\n")
            else:
                json.dump(self.log, fh, ensure_ascii=False, indent=2)
