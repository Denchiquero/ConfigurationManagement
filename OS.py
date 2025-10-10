import os
import shlex
import argparse
from VirtualFileSystem import VirtualFileSystem
from BFinterp import BrFck


class ShellEmulator:
    def __init__(self, vfs_xml: str = None, startup_script: str = None, exit_after_script: bool = False):
        self.current_user = 'user'
        self.is_sudo = False
        self.sudo_pwd = 'banana'
        self.vfs = VirtualFileSystem()
        self.running = True
        self.startup_script = startup_script
        self.in_script_mode = startup_script is not None
        self.exit_after_script = exit_after_script
        self.history = []

        if vfs_xml:
            if not self.vfs.load_from_xml(vfs_xml):
                print("Warning: Failed to load VFS from XML")
                self.running = False
        else:
            print("No file system to load")
            self.running = False

    def add_to_history(self, command: str):
        if command.strip() and command not in self.history:
            self.history.append(command.strip())
            if len(self.history) > 1000:
                self.history = self.history[-1000:]

    def get_prompt(self):
        current_dir = self.vfs.current_path
        display_dir = '~' if current_dir == "/home/user" else current_dir
        user_display = 'root' if self.is_sudo else self.current_user
        return f"{user_display}@DESKTOP:{display_dir}$ "

    def parse_command(self, command_line):
        try:
            expanded_line = os.path.expandvars(command_line)
            return shlex.split(expanded_line)
        except Exception as e:
            print(f"Command parse error: {e}")
            return None

    def execute_command(self, args):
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
                print(self.vfs.current_path)
                return True

            case "echo":
                print(' '.join(command_args))
                return True

            case "bf":
                os.system('cls')
                BrFck().main()
                return True

            case "tail":
                return self.cmd_tail(command_args)

            case "history":
                return self.cmd_history()

            case "chmod":
                return self.cmd_chmod(command_args)

            case "sudo":
                return self.cmd_sudo(command_args)

            case "whoami":
                print('root' if self.is_sudo else 'user')
                return True

            case _:
                print(f"Command not found: {command}")
                return not self.in_script_mode

    def cmd_ls(self, args):
        show_perms = False
        show_all = False
        target_path = self.vfs.current_path

        for arg in args:
            if arg.startswith("-"):
                if "m" in arg:
                    show_perms = True
                if "a" in arg:
                    show_all = True
            else:
                target_path = self.vfs.normalize_path(args[0])

        target_file = self.vfs.get_file(target_path)

        if not target_file:
            print(f"ls: cannot access '{target_path}': No such file or directory")
            return not self.in_script_mode

        if not target_file.is_directory:
            print(f"ls: '{target_path}': Not a directory")
            return not self.in_script_mode

        items = self.vfs.list_directory(target_path)
        for item in items:
            item_file = self.vfs.get_file(os.path.join(target_path, item).replace("\\", "/"))
            item_type = 'dir' if item_file.is_directory else 'file'
            if item_file and self.has_access(item_file, 'r'):
                output = f"{item}\t({item_type})"

                if show_perms:
                    perms = self.permissions_to_str(item_file.permissions)
                    owner = item_file.owner
                    output = f"{perms}\t{owner}\t{output}"
                print(output)

            elif item_file and not self.has_access(item_file, 'r') and show_all:
                print(f"{item} [access denied]")

        return True

    def has_access(self, file_obj, operation='r'):
        if self.is_sudo:
            return True

        if operation == 'r':
            check_bit = 0o444
        elif operation == 'w':
            check_bit = 0o222
        elif operation == 'x':
            check_bit = 0o111
        else:
            return False

        if self.current_user == file_obj.owner:
            return (file_obj.permissions & (check_bit & 0o700)) != 0

        return (file_obj.permissions & (check_bit & 0o007)) != 0

    def cmd_cd(self, args):
        if not args:
            return True

        new_path = self.vfs.normalize_path(args[0])
        target_file = self.vfs.get_file(new_path)

        if not target_file:
            print(f"cd: no such directory: {new_path}")
            return True

        if not target_file.is_directory:
            print(f"cd: not a directory: {new_path}")
            return True

        if not self.has_access(target_file, 'x'):
            print(f"cd: {new_path}: Access denied")
            return True

        self.vfs.current_path = new_path
        self.vfs.current_dir = target_file
        return True

    def cmd_cat(self, args):
        if not args:
            print("cat: missing file operand")
            return not self.in_script_mode

        success = True
        for file_path in args:
            abs_path = self.vfs.normalize_path(file_path)
            target_file = self.vfs.get_file(abs_path)

            if not target_file:
                print(f"cat: {file_path}: No such file or directory")
                success = False
                continue

            if target_file.is_directory:
                print(f"cat: {file_path}: Is a directory")
                success = False
                continue

            if not self.has_access(target_file, 'r'):
                print(f"cat: {file_path}: Access denied")
                success = False
                continue

            try:
                content = target_file.content.decode('utf-8')
                print(content)
            except UnicodeDecodeError:
                print(f"cat: {file_path}: Binary file")
                success = False

        return success or not self.in_script_mode

    def cmd_tail(self, args):
        if not args:
            print("tail: missing file operand")
            return not self.in_script_mode

        lines_count = 10
        files = []

        i = 0
        while i < len(args):
            arg = args[i]
            if arg.startswith('-'):
                if arg == '-n':
                    if i + 1 < len(args):
                        try:
                            lines_count = int(args[i + 1])
                            i += 1
                        except ValueError:
                            print(f"tail: invalid number of lines: '{args[i + 1]}'")
                            return False
                    else:
                        print("tail: option requires an argument -- 'n'")
                        return False
                else:
                    print(f"tail: invalid option -- '{arg[1:]}'")
                    return False
            else:
                files.append(arg)
            i += 1

        if not files:
            print("tail: missing file operand")
            return not self.in_script_mode

        success = True
        for file_path in files:
            abs_path = self.vfs.normalize_path(file_path)
            target_file = self.vfs.get_file(abs_path)

            if not target_file:
                print(f"tail: cannot open '{file_path}' for reading: No such file or directory")
                success = False
                continue

            if target_file.is_directory:
                print(f"tail: error reading '{file_path}': Is a directory")
                success = False
                continue

            if not self.has_access(target_file, 'r'):
                print(f"tail: {file_path}: Access denied")
                success = False
                continue

            try:
                content = target_file.content.decode('utf-8')
                lines = content.splitlines()

                if len(files) > 1:
                    print(f"==> {file_path} <==")

                start_index = max(0, len(lines) - lines_count)
                for line in lines[start_index:]:
                    print(line)

                if len(files) > 1 and file_path != files[-1]:
                    print()

            except UnicodeDecodeError:
                print(f"tail: {file_path}: Binary file")
                success = False

        return success or not self.in_script_mode

    def cmd_history(self):
        for i, command in enumerate(self.history, 1):
            print(f"{i:5}  {command}")
        return True

    def cmd_chmod(self, args):
        if not args or len(args) < 2:
            print("chmod: missing operand")
            print("Usage: chmod MODE FILE...")
            return not self.in_script_mode

        mode_str = args[0]
        files = args[1:]

        success = True
        for file_path in files:
            abs_path = self.vfs.normalize_path(file_path)
            target_file = self.vfs.get_file(abs_path)

            if not target_file:
                print(f"chmod: cannot access '{file_path}': No such file or directory")
                success = False
                continue

            try:
                if mode_str.isdigit():
                    mode = int(mode_str, 8)
                else:
                    mode = self.parse_symbolic_mode(mode_str, target_file.permissions)

                target_file.permissions = mode

            except ValueError as e:
                print(f"chmod: invalid mode: '{mode_str}'")
                success = False
                continue

        return success or not self.in_script_mode

    def parse_symbolic_mode(self, mode_str, current_mode):
        mode = current_mode

        if len(mode_str) < 2:
            return mode

        who = mode_str[0]
        op = mode_str[1]
        perms = mode_str[2:] if len(mode_str) > 2 else ""

        if who not in 'ugoa':
            who = 'a'
            op = mode_str[0]
            perms = mode_str[1:]

        if who == 'u':
            mask = 0o700
        elif who == 'g':
            mask = 0o070
        elif who == 'o':
            mask = 0o007
        else:  # 'a' - all
            mask = 0o777

        perm_value = 0
        if 'r' in perms:
            perm_value |= 0o444
        if 'w' in perms:
            perm_value |= 0o222
        if 'x' in perms:
            perm_value |= 0o111

        if op == '=':
            mode = (current_mode & ~mask) | (perm_value & mask)
        elif op == '+':
            mode = current_mode | (perm_value & mask)
        elif op == '-':
            mode = current_mode & ~(perm_value & mask)

        return mode

    def permissions_to_str(self, permissions):
        perm_str = ""
        perm_str += 'r' if permissions & 0o400 else '-'
        perm_str += 'w' if permissions & 0o200 else '-'
        perm_str += 'x' if permissions & 0o100 else '-'
        perm_str += 'r' if permissions & 0o040 else '-'
        perm_str += 'w' if permissions & 0o020 else '-'
        perm_str += 'x' if permissions & 0o010 else '-'
        perm_str += 'r' if permissions & 0o004 else '-'
        perm_str += 'w' if permissions & 0o002 else '-'
        perm_str += 'x' if permissions & 0o001 else '-'
        return perm_str

    def cmd_sudo(self, args):
        if not args:
            if self.is_sudo:
                self.is_sudo = False
                self.current_user = 'user'
                print("Sudo mode disabled")
            else:
                print("Usage: sudo <command> or 'sudo on' to enable sudo mode")
            return True

        if args[0] == 'on':
            if input("Insert sudo password: ") == self.sudo_pwd:
                self.is_sudo = True
                self.current_user = 'root'
                print("Sudo mode enabled")
                return True
        elif args[0] == 'off':
            self.is_sudo = False
            self.current_user = 'user'
            print("Sudo mode disabled")
            return True
        else:
            if input("Insert sudo password: ") == self.sudo_pwd:
                original_sudo = self.is_sudo
                self.is_sudo = True
                result = self.execute_command(args)
                self.is_sudo = original_sudo
                return result

    def run_script(self, script_path):
        try:
            if not os.path.exists(script_path):
                print(f"Script not found: {script_path}")
                return False

            with open(script_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            for line in lines:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue

                print(self.get_prompt() + line)
                self.add_to_history(line)

                args = self.parse_command(line)
                if args is None:
                    return False

                if not self.execute_command(args):
                    return False

            return True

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
                print("Script executed successfully. Exiting.")
                return

        while self.running:
            try:
                command_line = input(self.get_prompt()).strip()
                if not command_line:
                    continue

                self.add_to_history(command_line)
                args = self.parse_command(command_line)
                if args is not None:
                    self.execute_command(args)

            except KeyboardInterrupt:
                print("\nFor exit enter 'exit'")
            except EOFError:
                break
            except Exception as e:
                print(f"Error: {e}")


def main():
    parser = argparse.ArgumentParser(description='Shell Emulator with VFS')
    parser.add_argument('--script', '-s', help='Path to startup script')
    parser.add_argument('--exit-after-script', '-ex', action='store_true',
                        help='Exit after script execution')

    args = parser.parse_args()

    try:
        with open("vfs.xml", 'r', encoding='utf-8') as f:
            vfs_xml = f.read()
    except Exception as e:
        print(f"Error reading VFS file: {e}")
        return

    shell = ShellEmulator(
        vfs_xml=vfs_xml,
        startup_script=args.script,
        exit_after_script=args.exit_after_script
    )
    os.system('cls')
    shell.run()


if __name__ == "__main__":
    main()