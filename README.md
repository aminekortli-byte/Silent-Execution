# Silent Execution (Mini-Projet P4)

Une calculatrice Python (tkinter) qui peut lancer une simulation fictive d'un rançongiciel.
Elle lit un profil navigateur inventé, bloque et restaure des fichiers en mémoire, et journalise
chaque action. Aucun vrai fichier ni aucune donnée réelle n'est touché.

## Lancer (Python 3.8+, sans dépendance)
    python main.py
    python -m unittest -v

Ouvrir la simulation : bouton **Simulation**, ou taper `77019` puis `=`.

## Vérifications
1. **Catégorie absente** : charger `scenarios/scenario_missing.json`, puis « Lire le profil ».
   Attendu : credentials 1, cookies 0 (`CATEGORY_ABSENT`), history 2.
2. **Double blocage** : bouton « Audit F01 ». Attendu : `SUCCESS`, `ALREADY_BLOCKED`, `RESTORED` ;
   après la 2e tentative : 1 fichier bloqué, 2 tentatives, 1 blocage effectif.

## Architecture
- `main.py` : interface ; `simulator.py` : registre, états, compteurs, journal ; `calculator.py` : calcul sans `eval`.
- `scenarios/scenario_standard.json` : profil complet et 3 fichiers fictifs.
- `sample_log.json` : journal exporté avec `scenario_missing.json` (lecture du profil,
  deux blocages de F01, puis restauration).

## Choix et limites
- Les fichiers bloqués sont comptés à partir de leur état, pas du nombre de clics.
- Le registre et le journal disparaissent à la fermeture ou au chargement d'un autre scénario : exporter avant.
- La simulation montre la logique d'états et la traçabilité, pas le comportement d'un vrai rançongiciel
  (chiffrement, persistance, propagation).

## Utilisation de l'IA
Code, tests et README réalisés avec l'aide de Claude (Anthropic) et d'Antigravity (Gemini).
