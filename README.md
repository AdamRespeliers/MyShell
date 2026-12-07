# MyShell

Un petit shell Unix écrit en Python, en utilisant directement les appels système (`fork`, `execvp`, `waitpid`) plutôt que `subprocess`. Projet personnel pour comprendre comment fonctionne un vrai shell.

## Fonctionnalités

- Exécution de n'importe quelle commande du `PATH` (`ls`, `grep`, `cat`...)
- Variables d'environnement : `echo $HOME`
- Guillemets : `echo "bonjour le monde"`
- `Ctrl+C` annule la ligne en cours, `Ctrl+D` quitte
- Commandes intégrées : `cd`, `help`, `exit`

## Lancer le projet

Python 3 sur Linux ou macOS (`os.fork` n'existe pas sous Windows ; utiliser WSL).

```bash
python3 myshell.py
```

## Comment ça marche

1. `parse` découpe la ligne avec `shlex`.
2. `run_cmd` crée un processus fils (`fork`) qui lance le programme (`execvp`).
3. Le parent attend la fin du fils (`waitpid`).
4. `cd` est exécuté par le shell lui-même : un processus fils ne peut pas changer le dossier courant de son parent.

## Limites connues

Pas de pipes, de redirections ni d'historique pour l'instant.
