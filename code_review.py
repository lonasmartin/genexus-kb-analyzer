import json
from pathlib import Path
from typing import List, Dict
from xml_parser import GeneXusObject


class CodeReview:
    def __init__(self):
        self.file_issues: Dict[str, Dict] = {}

    def analyze_object(self, obj: GeneXusObject):
        file_name = obj.name + '.txt'
        
        if file_name not in self.file_issues:
            self.file_issues[file_name] = {
                'file': file_name,
                'issues': []
            }
        
        defined_vars = set()
        for var in obj.variables:
            var_name = var.get('name', '').lower()
            if var_name:
                defined_vars.add(var_name)
        
        used_vars = set()
        for var_name in obj.used_variables:
            if var_name:
                used_vars.add(var_name.lower())
        
        if not obj.is_transaction:
            undefined = used_vars - defined_vars
            issue_type = 'undefined'
        else:
            undefined = set()
            issue_type = None
        
        unused = defined_vars - used_vars
        
        existing_vars = set()
        for issue in self.file_issues[file_name]['issues']:
            existing_vars.add(issue.get('variable', ''))
        
        for var_name in undefined:
            if var_name and var_name not in existing_vars:
                self.file_issues[file_name]['issues'].append({
                    'variable': var_name,
                    'issue': 'undefined'
                })
                existing_vars.add(var_name)
        
        for var_name in unused:
            if var_name and var_name not in existing_vars:
                self.file_issues[file_name]['issues'].append({
                    'variable': var_name,
                    'issue': 'unused'
                })

    def generate_json(self, output_dir: Path) -> Path:
        output_path = output_dir / 'codereview.json'
        
        result = []
        for file_name, data in sorted(self.file_issues.items()):
            if data['issues']:
                result.append(data)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2)
        
        return output_path

    def get_reviews(self) -> List[Dict]:
        return list(self.file_issues.values())