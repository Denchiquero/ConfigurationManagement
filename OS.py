import os
import getpass
import socket
import shlex


class ShellEmulator:
    def __init__(self):
        self.username = getpass.getuser()
        self.hostname = socket.gethostname()
        self.current_dir = os.getcwd()
        self.running = True

    def getPrompt(self):

        home_dir = os.path.expanduser("~")
        if self.current_dir.startswith(home_dir):
            display_dir = "~" + self.current_dir[len(home_dir):]
        else:
            display_dir = self.current_dir

        return f"{self.username}@{self.hostname}:{display_dir} $ "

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
            print(f"Command: {command}")
            print(f"Args: {args[1:]}")

        elif command == "cd":
            print(f"Command: {command}")
            print(f"Args: {args[1:]}")

            if len(args) > 1:
                new_dir = args[1]
                try:
                    os.chdir(new_dir)
                    self.current_dir = os.getcwd()
                except Exception as e:
                    print(f"Dir change error: {e}")

        else:
            print(f"Command not found: {command}")

    def run(self):
        print("Emulator")
        print("-" * 50)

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