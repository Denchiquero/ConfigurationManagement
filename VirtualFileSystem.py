import os
import xml.etree.ElementTree as ET
import base64
from typing import List, Optional, Dict, Union
from VFSFile import VFSFile


class VirtualFileSystem:
    def __init__(self):
        self.root = VFSFile("", is_directory=True)
        self.current_dir = self.root
        self.current_path = "/home/user"

    def normalize_path(self, path: str) -> str:

        if not path.startswith("/"):
            path = os.path.join(self.current_path, path).replace("\\", "/")

        parts = []
        for part in path.split("/"):
            if part == "..":
                if parts:
                    parts.pop()
            elif part and part != ".":
                parts.append(part)

        return "/" + "/".join(parts)

    def get_file(self, path: str) -> Optional[VFSFile]:

        path = self.normalize_path(path)
        if path == "/":
            return self.root

        parts = [p for p in path.split("/") if p]
        current = self.root

        for part in parts:
            if part not in current.children:
                return None
            current = current.children[part]

        return current

    def create_file(self, path: str, content: bytes = b"", is_directory: bool = False,
                    permissions: int = None, owner: str = None, group: str = None) -> bool:

        path = self.normalize_path(path)
        parts = [p for p in path.split("/") if p]

        if not parts:
            return False

        current = self.root
        for i, part in enumerate(parts[:-1]):
            if part not in current.children:
                return False
            current = current.children[part]
            if not current.is_directory:
                return False

        filename = parts[-1]
        if filename in current.children:
            return False

        current.children[filename] = VFSFile(filename, content, is_directory, permissions, owner, group)
        return True

    def list_directory(self, path: str = "/") -> List[str]:

        target = self.get_file(path)
        if not target or not target.is_directory:
            return []

        return sorted(target.children.keys())

    def load_from_xml(self, xml_content: str) -> bool:

        try:
            root = ET.fromstring(xml_content)

            def process_element(element: ET.Element, current_path: str):
                name = element.get("name", "")
                if not name:
                    return

                full_path = os.path.join(current_path, name).replace("\\", "/")

                perm_str = element.get("permissions")
                permissions = None
                if perm_str and perm_str.isdigit():
                    permissions = int(perm_str, 8)

                owner = element.get("owner", "user")
                group = element.get("group", "users")

                if element.tag == "directory":
                    self.create_file(full_path, is_directory=True,
                                     permissions=permissions, owner=owner, group=group)

                    for child in element:
                        process_element(child, full_path)
                elif element.tag == "file":
                    content = element.text or ""

                    if element.get("encoding") == "base64":
                        try:
                            content_bytes = base64.b64decode(content)
                        except:
                            content_bytes = content.encode('utf-8')
                    else:
                        content_bytes = content.encode('utf-8')
                    self.create_file(full_path, content_bytes, is_directory=False,
                                     permissions=permissions, owner=owner, group=group)

            self.root.children.clear()

            for child in root:
                process_element(child, "/")

            return True

        except Exception as e:
            print(f"Error loading VFS from XML: {e}")
            return False