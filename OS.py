import os
import shlex
from BFinterp import BrFck

class ShellEmulator:
    def __init__(self):
        self.username = 'user' #getpass.getuser()
        self.hostname = 'DESKTOP' #socket.gethostname()
        self.current_dir = '~' #os.getcwd()
        self.running = True

    def getPrompt(self):
        return f"{self.username}@{self.hostname}:{self.current_dir}$"

    def parseCommand(self, command_line):
        try:
            expanded_line = os.path.expandvars(command_line)
            return shlex.split(expanded_line)
        except Exception as e:
            print(f"Command parse error: {e}")
            return None

    def executeCommand(self, args):
        if not args:
            return

        command = args[0]

        if command == "exit":
            self.running = False

        elif command == "ls":
            print(f"{command} {' '.join(args[1:])}")

        elif command == "cd":
            print(f"{command} {' '.join(args[1:])}")

        elif command == "bf":
            os.system('cls')
            bf = BrFck()
            bf.main()

        else:
            print(f"Command not found: {command}")

    def run(self):
        print("Emulator")

        while self.running:
            try:
                command_line = input(self.getPrompt()).strip()

                if not command_line:
                    continue

                args = self.parseCommand(command_line)
                if args is None:
                    continue

                self.executeCommand(args)

            except KeyboardInterrupt:
                print("\nFor exit enter 'exit'")
            except EOFError:
                break
            except Exception as e:
                print(f"Error: {e}")


def main():
    shell = ShellEmulator()
    os.system('cls')
    shell.run()


if __name__ == "__main__":
    main()