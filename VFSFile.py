from typing import List, Optional, Dict, Union
class VFSFile:
    def __init__(self, name: str, content: bytes = b"", is_directory: bool = False):
        self.name = name
        self.content = content
        self.is_directory = is_directory
        self.children: Dict[str, 'VFSFile'] = {}