from typing import List, Optional, Dict, Union
class VFSFile:
    def __init__(self, name: str, content: bytes = b"", is_directory: bool = False, permissions: int = None, owner: str = None, group: str = None):
        self.name = name
        self.content = content
        self.is_directory = is_directory
        self.children: Dict[str, 'VFSFile'] = {}
        self.permissions = permissions if permissions is not None else (0o755 if is_directory else 0o644)
        self.owner = owner if owner is not None else "user"
        self.group = group if group is not None else "users"