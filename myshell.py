"""MyShell : un petit shell Unix écrit en Python."""
import os
import sys
import shlex


class MyShell:
    def __init__(self):
        self.line = ""
        self.user = os.getlogin()
        self.builtins = {
            "cd": self.cd,
            "help": self.help,
        }

    def help(self, args):
        print("Bienvenu sur mon shell personel !!!")
        print("Vous avez accès à un shell classique complètement écris en python.")

    def cd(self, args):
        if len(args) > 1:
            print("cd: trop d'arguments")
            return

        # Sans argument, on va dans le dossier personnel comme dans bash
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
        except EOFError:  # Ctrl+D quitte le shell
            self.line = "exit"
        except KeyboardInterrupt:  # Ctrl+C annule juste la ligne en cours
            print()
            self.line = ""

    def parse(self):
        self.line = os.path.expandvars(self.line)
        try:
            return shlex.split(self.line)
        except ValueError:
            print("Vous avez laissez un guillement ouvert.")
            return None

    def run_cmd(self, cmd):
        # Les commandes internes tournent dans le shell lui-même (cd doit changer SON dossier)
        if cmd[0] in self.builtins:
            self.builtins[cmd[0]](cmd[1:])
            return

        pid = os.fork()
        if pid == 0:
            try:
                os.execvp(cmd[0], cmd)
            except Exception as e:
                print(f"{cmd[0]}: {e}", file=sys.stderr)
            os._exit(1)
        os.waitpid(pid, 0)

    def run(self):
        while True:
            self.get_user_input()

            if self.line == "":
                continue
            elif self.line == "exit":
                break

            cmd = self.parse()
            if cmd:
                self.run_cmd(cmd)


if __name__ == "__main__":
    MyShell().run()
