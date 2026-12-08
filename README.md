# MyShell

Un petit shell Unix écrit en Python a la main (pas de Claude Code ou de ChatGPT pour ce projet), en utilisant directement les appels système (`fork`, `execvp`, `pipe`, `dup2`, `waitpid`) plutôt que `subprocess`. Projet personnel pour comprendre comment fonctionne un vrai shell.

## Fonctionnalités

- Exécution de n'importe quelle commande du `PATH` (`ls`, `grep`, `cat`...)
- Variables d'environnement : `echo $HOME`
- Guillemets : `echo "bonjour le monde"`
- `Ctrl+C` annule la ligne en cours, `Ctrl+D` quitte
- Commandes intégrées : `cd`, `help`, `exit`
- Redirections : `<`, `>`, `>>`
- Pipes : `ls | grep py | wc -l`
- Historique et gestion des flêches du clavier

## Lancer le projet

Python 3 sur Linux ou macOS (`os.fork` et le module `readline` n'existent pas sous Windows ; utiliser WSL).

```bash
python3 myshell.py
```

## Exemple

```
adam$MyShell> echo "salut" > f.txt
adam$MyShell> cat f.txt | tr a-z A-Z
SALUT
adam$MyShell> cd ..
adam$..> exit
```


## Comment ça marche

1. `parse` découpe la ligne avec `shlex` et sépare les commandes sur `|`.
2. `run_cmd` crée un processus fils par commande (`fork`) et les relie avec des `pipe`.
3. Chaque fils applique ses redirections (`dup2`), puis lance le programme (`execvp`).
4. Le parent attend la fin de tous les fils (`waitpid`).


## Limites connues

Pas de `&&`, `;`, `&` (tâches en arrière-plan), jokers (`*`), ni de redirection de `stderr` (`2>`).