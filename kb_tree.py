from pathlib import Path
import json
from typing import Set


class KbTreeBuilder:
    def __init__(self, root_dir: Path):
        self.root_dir = root_dir
        self.kb_src_dir = root_dir / 'Kb_src'
        self.kbtree_file = root_dir / 'kbtree'
        self.generated_dirs: Set[str] = set()

    def generate_kbtree(self):
        if not self.kb_src_dir.exists():
            return
        
        tree_structure = self._build_tree_structure(self.kb_src_dir)
        
        with open(self.kbtree_file, 'w', encoding='utf-8') as f:
            f.write(self._format_tree(tree_structure, 0))
        
        return str(self.kbtree_file)

    def _build_tree_structure(self, directory: Path) -> dict:
        tree = {'name': directory.name, 'type': 'directory', 'children': []}
        
        try:
            entries = sorted(directory.iterdir(), key=lambda x: (not x.is_dir(), x.name))
        except PermissionError:
            return tree
        
        for entry in entries:
            self.generated_dirs.add(str(entry))
            
            if entry.is_dir():
                child_tree = self._build_tree_structure(entry)
                tree['children'].append(child_tree)
            elif entry.suffix == '.txt':
                tree['children'].append({
                    'name': entry.name,
                    'type': 'file',
                    'path': str(entry.relative_to(self.root_dir))
                })
        
        return tree

    def _format_tree(self, tree: dict, indent: int) -> str:
        lines = []
        prefix = '  ' * indent
        
        if tree['type'] == 'directory':
            lines.append(f'{prefix}{tree["name"]}/')
            for child in tree.get('children', []):
                lines.append(self._format_tree(child, indent + 1))
        else:
            lines.append(f'{prefix}{tree["name"]}')
        
        return '\n'.join(lines)

    def get_generated_dirs(self) -> Set[str]:
        return self.generated_dirs