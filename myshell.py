"""MyShell : un petit shell Unix écrit en Python."""
import os
import sys
import shlex
import signal
import readline
from pathlib import Path
from itertools import groupby


class MyShell:
    def __init__(self):
        self.line = ""
        self.user = os.getlogin()
        self.history = Path.cwd() / ".myshell_history"

        open(self.history, "a")
        readline.set_history_length(1000)
        readline.read_history_file(self.history)

        self.builtins = {
            "cd": self.cd,
            "help": self.help,
        }
        self.parent_builtins = {"cd"}

    def help(self, args):
        print("Bienvenu sur mon shell personel !!!")
        print("Vous avez accès à un shell classique complètement écris en python.")

    def cd(self, args):
        if len(args) > 1:
            print("cd: trop d'arguments")
            return

        path = os.path.expanduser(args[0] if args else "~")

        try:
            os.chdir(path)
        except FileNotFoundError:
            print(f"cd: '{path}' n'existe pas.")
        except NotADirectoryError:
            print(f"cd: '{path}' est un fichier, pas un dossier.")
        except PermissionError:
            print(f"cd: '{path}' a besoin de permissions que vous n'avez pas.")

    def get_user_input(self):
        cwd = os.path.basename(os.getcwd()) or "/"
        try:
            self.line = input(f"{self.user}${cwd}> ").strip()
        except EOFError:
            self.line = "exit"
        except KeyboardInterrupt:
            print()
            self.line = ""

    def parse(self):
        self.line = os.path.expandvars(self.line)

        try:
            lexer = shlex.shlex(self.line, posix=True, punctuation_chars=True)
            lexer.whitespace_split = True
            cmd = list(lexer)
        except ValueError:
            print("Vous avez laissez un guillement ouvert.")
            return None

        cmds = [list(group) for key, group in groupby(cmd, lambda x: x == "|") if not key]
        return cmds

    def apply_redirections(self, cmd):
        clean_cmd = []
        j = 0
        while j < len(cmd):
            if cmd[j] in ("<", ">", ">>"):
                if j + 1 >= len(cmd):
                    raise ValueError("fichier manquant après la redirection")

                path = cmd[j + 1]
                fd2 = 1
                flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND

                if cmd[j] == "<":
                    fd2 = 0
                    flags = os.O_RDONLY
                elif cmd[j] == ">":
                    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC

                fd = os.open(path, flags, 0o644)
                os.dup2(fd, fd2)
                os.close(fd)
                j += 2
            else:
                clean_cmd.append(cmd[j])
                j += 1
        return clean_cmd

    def run_cmd(self, cmds):
        pids = []
        prev_r = None

        for i, cmd in enumerate(cmds):
            last = i == len(cmds) - 1
            r = w = None
            if not last:
                r, w = os.pipe()

            if cmd and cmd[0] in self.parent_builtins:
                self.builtins[cmd[0]](cmd[1:])

            pid = os.fork()

            if pid == 0:
                try:
                    signal.signal(signal.SIGINT, signal.SIG_DFL)

                    if prev_r is not None:
                        os.dup2(prev_r, 0)
                        os.close(prev_r)

                    if not last:
                        os.close(r)
                        os.dup2(w, 1)
                        os.close(w)

                    clean_cmd = self.apply_redirections(cmd)

                    if not clean_cmd or clean_cmd[0] in self.parent_builtins:
                        os._exit(0)

                    if clean_cmd[0] in self.builtins:
                        self.builtins[clean_cmd[0]](clean_cmd[1:])
                        sys.stdout.flush()  
                        os._exit(0)

                    os.execvp(clean_cmd[0], clean_cmd)
                except Exception as e:
                    print(f"{cmd[0]}: {e}", file=sys.stderr)
                os._exit(1)

            pids.append(pid)
            if prev_r is not None: os.close(prev_r)
            if w is not None: os.close(w)
            prev_r = r

        signal.signal(signal.SIGINT, signal.SIG_IGN)
        for pid in pids:
            os.waitpid(pid, 0)
        signal.signal(signal.SIGINT, signal.default_int_handler)

    def run(self):
        while True:
            self.get_user_input()

            if self.line == "":
                continue
            elif self.line == "exit":
                break

            cmds = self.parse()
            if cmds is None:
                continue

            self.run_cmd(cmds)
            readline.write_history_file(self.history)


if __name__ == "__main__":
    myshell = MyShell()
    myshell.run()
