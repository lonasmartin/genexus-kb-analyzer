from pathlib import Path
from typing import Optional
from xml_parser import GeneXusObject


class FileGenerator:
    def __init__(self, output_dir: Path):
        self.output_dir = output_dir
        self.kb_src_dir = output_dir / 'Kb_src'
        self.generated_files: list[str] = []

    def generate_object_file(self, obj: GeneXusObject) -> Path:
        module_path = self._get_module_path(obj)
        file_dir = self.kb_src_dir / module_path
        file_dir.mkdir(parents=True, exist_ok=True)
        
        file_name = f"{obj.name}.txt"
        file_path = file_dir / file_name
        
        content = self._build_object_content(obj)
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        self.generated_files.append(str(file_path))
        return file_path

    def _get_module_path(self, obj: GeneXusObject) -> str:
        if obj.module_name:
            return obj.module_name.replace('.', '/')
        return 'Root'

    def _build_object_content(self, obj: GeneXusObject) -> str:
        lines = []
        
        lines.append('=' * 60)
        lines.append('HEADER')
        lines.append('=' * 60)
        lines.append(f'Object Name: {obj.name}')
        lines.append(f'Object Type: {obj.type}')
        lines.append(f'GUID: {obj.guid}')
        lines.append('')
        
        lines.append('=' * 60)
        lines.append('[DESCRIPTION]')
        lines.append('=' * 60)
        lines.append(obj.description if obj.description else '(none)')
        lines.append('')
        
        lines.append('=' * 60)
        lines.append('ATTRIBUTES')
        lines.append('=' * 60)
        if obj.attributes:
            for attr in obj.attributes:
                key_marker = '[KEY]' if attr.get('is_key') else ''
                nullable_marker = '[NULLABLE]' if attr.get('is_nullable') else ''
                redundant_marker = '[REDUNDANT]' if attr.get('is_redundant') else ''
                level = attr.get('level', '')
                lines.append(f'{attr["name"]:40} {level:20} {key_marker} {nullable_marker} {redundant_marker}')
        else:
            lines.append('(none)')
        lines.append('')
        
        lines.append('=' * 60)
        lines.append('RULES')
        lines.append('=' * 60)
        if obj.rules:
            for rule in obj.rules:
                lines.append(rule)
        else:
            lines.append('(none)')
        lines.append('')
        
        lines.append('=' * 60)
        lines.append('CONDITIONS')
        lines.append('=' * 60)
        if obj.conditions:
            for condition in obj.conditions:
                lines.append(condition)
        else:
            lines.append('(none)')
        lines.append('')
        
        lines.append('=' * 60)
        lines.append('[VARIABLES]')
        lines.append('=' * 60)
        if obj.variables:
            for var in obj.variables:
                var_name = var.get('name', '')
                var_type = var.get('type', 'VarChar')
                status = var.get('status', 'DEFINED')
                lines.append(f'{var_name}|{var_type}|{status}')
        else:
            lines.append('(none)')
        lines.append('')
        
        lines.append('=' * 60)
        lines.append('DEPENDENCIES')
        lines.append('=' * 60)
        if obj.dependencies:
            for dep in obj.dependencies:
                lines.append(dep)
        else:
            lines.append('(none)')
        lines.append('')
        
        lines.append('=' * 60)
        lines.append('SOURCE')
        lines.append('=' * 60)
        lines.append(obj.source if obj.source else '(none)')
        lines.append('')
        
        return '\n'.join(lines)

    def get_generated_files(self) -> list[str]:
        return self.generated_files