import os
import shlex
from BFinterp import BrFck
import argparse

class ShellEmulator:
    def __init__(self, vfs_path=None, startup_script=None, exit_after_script=False):
        self.username = 'user'
        self.hostname = 'DESKTOP'
        self.current_dir = '/'
        self.running = True
        self.startup_script = startup_script
        self.in_script_mode = startup_script is not None
        self.exit_after_script = exit_after_script

        self.vfs = {
            "home": {
                "user": {
                    "documents": {
                        "readme.txt": "This is the content of readme file."
                    },
                    "file1.txt": "Content of file1.",
                    "script.sh": "echo 'Hello from VFS!'\ncat /home/user/file1.txt\npwd"
                }
            },
            "bin": {
                "ls": "List directory contents",
                "cat": "Concatenate and display files",
                "pwd": "Print working directory"
            },
            "etc": {
                "hostname": "DESKTOP",
                "passwd": "user:x:1000:1000:User:/home/user:/bin/bash"
            },
            "test.txt": "This is a test file in root directory."
        }

    def getPrompt(self):
        return f"{self.username}@{self.hostname}:{ '~' if self.current_dir == '/' else self.current_dir}$"

    def parseCommand(self, command_line):
        try:
            expanded_line = os.path.expandvars(command_line)
            return shlex.split(expanded_line)
        except Exception as e:
            print(f"Command parse error: {e}")
            return None

    def executeCommand(self, args):
        if not args:
            return True

        command = args[0]
        command_args = args[1:] if len(args) > 1 else []

        match command:
            case "exit":
                self.running = False
                return False

            case "ls":
                return self.cmd_ls(command_args)

            case "cd":
                return self.cmd_cd(command_args)

            case "cat":
                return self.cmd_cat(command_args)

            case "pwd":
                print(self.current_dir)
                return True

            case "echo":
                self.cmd_echo(command_args)
                return True

            case "bf":
                os.system('cls')
                BrFck().main()
                return True

            case _:
                print(f"Command not found: {command}")
                if self.in_script_mode:
                    return False
                return True

    def cmd_ls(self, args):
        target_path = self.current_dir
        if args:
            target_path = self.resolve_path(args[0])

        item = self.get_item_from_vfs(target_path)

        if item is None:
            print(f"ls: cannot access '{target_path}': No such file or directory")
            if self.in_script_mode:
                return False
            return True
        if self.is_directory(item):
            for name in sorted(item.keys()):
                item_type = "dir" if self.is_directory(item[name]) else "file"
                print(f"{name}\t({item_type})")
        else:
            print(target_path.split('/')[-1] + "\t(file)")
        return True

    def cmd_cd(self, args):
        if not args:
            new_path = "/home/user"
        else:
            new_path = self.resolve_path(args[0])

        item = self.get_item_from_vfs(new_path)

        if item is None:
            print(f"cd: no such directory: {new_path}")
            if self.in_script_mode:
                return False
            return True

        if not self.is_directory(item):
            print(f"cd: not a directory: {new_path}")
            if self.in_script_mode:
                return False
            return True

        self.current_dir = new_path
        return True

    def cmd_cat(self, args):
        if not args:
            print("cat: missing file operand")
            if self.in_script_mode:
                return False
            return True
        success = True
        for file_path in args:
            abs_path = self.resolve_path(file_path)
            item = self.get_item_from_vfs(abs_path)

            if item is None:
                print(f"cat: {file_path}: No such file or directory")
                success = False
                continue

            if self.is_directory(item):
                print(f"cat: {file_path}: Is a directory")
                success = False
                continue
            print(item)

        if self.in_script_mode and not success:
            return False
        return True

    def cmd_echo(self, args):
        print(' '.join(args))

    def run_script(self, script_path):
        try:
            if os.path.exists(script_path):
                with open(script_path, 'r', encoding='utf-8') as f:
                    lines = f.readlines()

                for line in lines:
                    line = line.strip()
                    if not line or line.startswith('#'):
                        continue

                    print(self.getPrompt() + " " + line)

                    args = self.parseCommand(line)
                    if args is None:
                        return False

                    should_continue = self.executeCommand(args)
                    if not should_continue:
                        return False

                return True
            else:
                print(f"Script not found: {script_path}")
                return False

        except Exception as e:
            print(f"Error executing script: {e}")
            return False

    def run(self):
        print("Emulator")

        if self.startup_script:
            script_success = self.run_script(self.startup_script)
            self.in_script_mode = False

            if not script_success:
                print("Script failed. Exiting.")
                return
            if self.exit_after_script:
                print("Script executed sucessfully. Exiting.")
                return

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

    def resolve_path(self, path):
        if path.startswith('/'):
            return path
        else:
            return os.path.normpath(os.path.join(self.current_dir, path)).replace('\\', '/')

    def get_item_from_vfs(self, path):
        try:
            if path == '/':
                return self.vfs

            parts = [part for part in path.split('/') if part]
            current = self.vfs

            for part in parts:
                if part not in current:
                    return None
                current = current[part]

            return current
        except:
            return None

    def is_directory(self, item):
        return isinstance(item, dict)

    def is_file(self, item):
        return isinstance(item, str)


def main():
    parser = argparse.ArgumentParser(description='Shell Emulator')
    parser.add_argument('--vfs', '-v', help='Path to VFS location (for debug output only)')
    parser.add_argument('--script', '-s', help='Path to startup script')
    parser.add_argument('--exit-after-script', '-ex', help='exiting after script')

    args = parser.parse_args()
    shell = ShellEmulator(vfs_path=args.vfs, startup_script=args.script, exit_after_script=args.exit_after_script)
    os.system('cls')
    shell.run()


if __name__ == "__main__":
    main()