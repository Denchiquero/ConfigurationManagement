import os
import shlex
import argparse
from VirtualFileSystem import VirtualFileSystem
from BFinterp import BrFck

class ShellEmulator:
    def __init__(self, vfs_xml: str = None, startup_script: str = None, exit_after_script: bool = False):
        self.username = 'user'
        self.hostname = 'DESKTOP'
        self.vfs = VirtualFileSystem()
        self.running = True
        self.startup_script = startup_script
        self.in_script_mode = startup_script is not None
        self.exit_after_script = exit_after_script
        self.history = []
        self.temp_xml_file = None

        if vfs_xml:
            if not self.vfs.load_from_xml(vfs_xml):
                print("Warning: Failed to load VFS from XML")
            else:
                self.create_temp_xml_file(vfs_xml)

    def add_to_history(self, command: str):
        if command.strip() and command not in self.history:
            self.history.append(command.strip())
            if len(self.history) > 1000:
                self.history = self.history[-1000:]

    def create_temp_xml_file(self, xml_content: str):
        try:
            import tempfile
            fd, self.temp_xml_file = tempfile.mkstemp(suffix='.xml', prefix='vfs_')
            with os.fdopen(fd, 'w', encoding='utf-8') as f:
                f.write(xml_content)
        except Exception as e:
            print(f"Warning: Could not create temp XML file: {e}")

    def cleanup_temp_files(self):
        if self.temp_xml_file and os.path.exists(self.temp_xml_file):
            os.unlink(self.temp_xml_file)


    def get_prompt(self):
        current_dir = self.vfs.current_path
        display_dir = '~' if current_dir == "/home/user" else current_dir
        return f"{self.username}@{self.hostname}:{display_dir}$ "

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
                self.cmd_echo(command_args)
                return True

            case "bf":
                os.system('cls')
                BrFck().main()
                return True

            case "vfs_info":
                return self.cmd_vfs_info()

            case "tail":
                return self.cmd_tail(command_args)

            case "history":
                return self.cmd_history()

            case _:
                print(f"Command not found: {command}")
                if self.in_script_mode:
                    return False
                return True

    def cmd_ls(self, args):
        target_path = self.vfs.current_path
        if args:
            target_path = self.vfs.normalize_path(args[0])

        target_file = self.vfs.get_file(target_path)

        if not target_file:
            print(f"ls: cannot access '{target_path}': No such file or directory")
            if self.in_script_mode:
                return False
            return True

        if not target_file.is_directory:
            print(f"ls: '{target_path}': Not a directory")
            if self.in_script_mode:
                return False
            return True

        items = self.vfs.list_directory(target_path)
        for item in items:
            item_file = self.vfs.get_file(os.path.join(target_path, item).replace("\\", "/"))
            item_type = "dir" if item_file and item_file.is_directory else "file"
            print(f"{item}\t({item_type})")

        return True

    def cmd_cd(self, args):
        if not args:
            new_path = "/home/user"
        else:
            new_path = self.vfs.normalize_path(args[0])

        target_file = self.vfs.get_file(new_path)

        if not target_file:
            print(f"cd: no such directory: {new_path}")
            if self.in_script_mode:
                return False
            return True

        if not target_file.is_directory:
            print(f"cd: not a directory: {new_path}")
            if self.in_script_mode:
                return False
            return True

        self.vfs.current_path = new_path
        self.vfs.current_dir = target_file
        return True

    def cmd_cat(self, args):
        if not args:
            print("cat: missing file operand")
            if self.in_script_mode:
                return False
            return True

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

            try:
                content = target_file.content.decode('utf-8')
                print(content)
            except UnicodeDecodeError:
                print(f"cat: {file_path}: Binary file")
                success = False

        if self.in_script_mode and not success:
            return False
        return True

    def cmd_echo(self, args):
        print(' '.join(args))

    def cmd_tail(self, args):
        if not args:
            print("tail: missing file operand")
            if self.in_script_mode:
                return False
            return True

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
            if self.in_script_mode:
                return False
            return True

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

        if self.in_script_mode and not success:
            return False
        return True

    def cmd_history(self):
        for i, command in enumerate(self.history, 1):
            print(f"{i:5}  {command}")
        return True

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
                self.cleanup_temp_files()
                return
            if self.exit_after_script:
                print("Script executed successfully. Exiting.")
                self.cleanup_temp_files()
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

        self.cleanup_temp_files()

    def get_item_from_vfs(self, path):
        if path == '/':
            return self.vfs

        parts = [part for part in path.split('/') if part]
        current = self.vfs

        for part in parts:
            if part not in current:
                return None
            current = current[part]

        return current

    def cmd_vfs_info(self):
        print("VFS Information:")
        print(f"Current path: {self.vfs.current_path}")
        print(f"Root contents: {len(self.vfs.root.children)} items")

        if self.temp_xml_file:
            print(f"Temp XML: {self.temp_xml_file}")
            try:
                with open(self.temp_xml_file, 'r', encoding='utf-8') as f:
                    content = f.read()
                    print(f"XML size: {len(content)} bytes")
            except:
                print("Could not read temp XML file")
        return True

    def is_directory(self, item):
        return isinstance(item, dict)

    def is_file(self, item):
        return isinstance(item, str)


def create_sample_vfs_xml(complexity: str = "deep_structure") -> str:

    if complexity == "minimal":
        return '''<?xml version="1.0"?>
<vfs>
    <file name="readme.txt">This is a minimal VFS example</file>
</vfs>'''

    elif complexity == "multiple_files":
        return '''<?xml version="1.0"?>
<vfs>
    <directory name="home">
        <directory name="user">
            <file name="document1.txt">Content of document 1</file>
            <file name="document2.txt">Content of document 2</file>
            <file name="script.sh">#!/bin/bash
echo "Hello from script"
ls -la</file>
        </directory>
    </directory>
    <directory name="etc">
        <file name="config.conf"># Sample configuration
hostname=test-pc
user=admin</file>
    </directory>
    <file name="root_file.txt">This file is in root directory</file>
</vfs>'''

    elif complexity == "deep_structure":
        return '''<?xml version="1.0"?>
<vfs>
    <directory name="level1">
        <file name="file1.txt">Level 1 file
line 2
line 3
HEADER
to buy:
1) bread
2) milk
3) onions
4) potato
5) cookies
6) beer
to do:
merge project
sleep (optional)
mop the floor</file>
        <directory name="level2">
            <file name="file2.txt">Level 2 file</file>
            <directory name="level3">
                <file name="file3.txt">Level 3 file</file>
                <directory name="level4">
                    <file name="deep_file.txt">This is a very deep file!</file>
                </directory>
            </directory>
        </directory>
    </directory>
    <directory name="projects">
        <directory name="web">
            <file name="index.html">&lt;html&gt;&lt;body&gt;Hello World!&lt;/body&gt;&lt;/html&gt;</file>
            <file name="style.css">body { color: blue; }</file>
        </directory>
        <directory name="scripts">
            <file name="backup.py">#!/usr/bin/env python3
print("Backup script")</file>
        </directory>
    </directory>
    <file name="readme.md"># Project Structure

This demonstrates deep directory structure
with multiple levels and file types.</file>
</vfs>'''

    else:
        return '''<?xml version="1.0"?>
<vfs>
    <file name="default.txt">Default VFS content</file>
</vfs>'''


def main():
    parser = argparse.ArgumentParser(description='Shell Emulator with VFS')
    parser.add_argument('--vfs-xml', help='VFS XML content as string')
    parser.add_argument('--vfs-file', help='Path to VFS XML file')
    parser.add_argument('--vfs-type', choices=['minimal', 'multiple_files', 'deep_structure'],
                        help='Use built-in VFS template')
    parser.add_argument('--script', '-s', help='Path to startup script')
    parser.add_argument('--exit-after-script', '-ex', action='store_true',
                        help='Exit after script execution')

    args = parser.parse_args()

    vfs_xml = None

    if args.vfs_xml:
        vfs_xml = args.vfs_xml
    elif args.vfs_file:
        try:
            with open(args.vfs_file, 'r', encoding='utf-8') as f:
                vfs_xml = f.read()
        except Exception as e:
            print(f"Error reading VFS file: {e}")
            return
    elif args.vfs_type:
        vfs_xml = create_sample_vfs_xml(args.vfs_type)
    else:
        vfs_xml = create_sample_vfs_xml("deep_structure")

    shell = ShellEmulator(
        vfs_xml=vfs_xml,
        startup_script=args.script,
        exit_after_script=args.exit_after_script
    )
    os.system('cls')
    shell.run()


if __name__ == "__main__":
    main()