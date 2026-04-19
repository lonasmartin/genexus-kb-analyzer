import re
from lxml import etree
from pathlib import Path
from typing import Optional


BUILTIN_KEYWORDS = {
    'if', 'else', 'endif', 'do', 'enddo', 'case', 'endcase', 'for', 'endfor',
    'while', 'endwhile', 'when', 'otherwise', 'exit', 'return', 'new', 'endnew',
    'in', 'out', 'inout', 'sub', 'endsub', 'function', 'endfun',
    'and', 'or', 'not', 'on', 'off', 'to', 'from', 'step', 'using',
    'parm', 'msg', 'error', 'warn', 'none', 'all', 'after', 'before',
    'call', 'endcall', 'nofilter', 'fail', 'retry', 'then',
    'isempty', 'isnull', 'isnotempty', 'isnotnull',
    'is', 'isa', 'class', 'instance', 'self',
}

BUILTIN_FUNCTIONS = {
    'abs', 'chr', 'concat', 'contains', 'date', 'day', 'empty', 'len',
    'lower', 'ltrim', 'max', 'min', 'mod', 'now', 'null', 'round',
    'rtrim', 'str', 'substring', 'time', 'trim', 'upper', 'year',
    'int', 'val', 'dtoc', 'ctod', 'dtot', 'ttod', 'eject', 'getcod',
    'encode', 'round', 'even', 'odd', 'sqrt', 'log', 'exp', 'pi',
    'sin', 'cos', 'tan', 'asin', 'acos', 'atan', 'sinh', 'cosh', 'tanh',
    'random', 'srandom', 'auc', 'dque', 'lock', 'unlock', 'field',
    'attr', 'attrib', 'type', 'size', 'like', 'mask', 'format',
    'dstr', 'dval', 'ctob', 'btoa', 'md5', 'sha1', 'sha256',
    'left', 'right', 'mid', 'instr', 'replace', 'insert', 'delete',
    'reverse', 'adddate', 'addtime', 'diff', 'elapsed', 'workdays',
    'nullif', 'coalesce', 'iif', 'decode', 'greatest', 'least',
    'nvl', 'nvl2', 'nullsfirst', 'nullslast', 'rank', 'dense_rank',
    'row_number', 'lead', 'lag', 'first_value', 'last_value', 'nth_value',
    'count', 'sum', 'avg', 'min', 'max', 'listagg', 'collect',
    'xmlelement', 'xmlexists', 'xmlparse', 'xmlserialize', 'xmlforest',
    'xmlagg', 'existsnode', 'extract', 'extractvalue', 'updatexml',
    'k2btrm', 'k2btrnmode', 'k2btrn', 'k2berrviewer', 'k2btheme',
    'k2btoolbar', 'k2bmenu', 'k2blist', 'k2bgrid', 'k2btabs',
    'k2bcontainer', 'k2bpanel', 'k2btab', 'k2bcontext',
}


class GeneXusObject:
    def __init__(self):
        self.guid: str = ""
        self.name: str = ""
        self.obj_class: str = ""
        self.type: str = ""
        self.description: str = ""
        self.is_transaction: bool = False
        self.module_guid: str = ""
        self.module_name: str = ""
        self.parent: str = ""
        self.parent_type: str = ""
        self.rules: list[str] = []
        self.source: str = ""
        self.conditions: list[str] = []
        self.variables: list[dict] = []
        self.used_variables: list[str] = []
        self.dependencies: list[str] = []
        self.attributes: list[dict] = []
        self.levels: list[dict] = []

    def to_dict(self) -> dict:
        return {
            'guid': self.guid,
            'name': self.name,
            'obj_class': self.obj_class,
            'type': self.type,
            'description': self.description,
            'is_transaction': self.is_transaction,
            'module_guid': self.module_guid,
            'module_name': self.module_name,
            'parent': self.parent,
            'parent_type': self.parent_type,
            'rules': self.rules,
            'source': self.source,
            'conditions': self.conditions,
            'variables': self.variables,
            'dependencies': self.dependencies,
            'attributes': self.attributes,
            'levels': self.levels,
        }


class GeneXusParser:
    def __init__(self):
        self.objects: list[GeneXusObject] = []
        self.modules: dict[str, str] = {}

    def parse_file(self, xml_path: Path) -> list[GeneXusObject]:
        tree = etree.parse(str(xml_path))
        root = tree.getroot()
        
        if root.tag != 'ExportFile':
            raise ValueError(f"Invalid root tag: {root.tag}. Expected 'ExportFile'")
        
        self._parse_modules(root)
        objects_container = root.find('.//Objects')
        if objects_container is None:
            raise ValueError("No <Objects> container found in XML")
        
        for obj_element in objects_container.findall('Object'):
            obj = self._parse_object(obj_element)
            if obj:
                self.objects.append(obj)
        
        return self.objects

    def _parse_modules(self, root: etree._Element):
        for obj_elem in root.findall('.//Object'):
            module_guid = obj_elem.get('moduleGuid')
            module_name = obj_elem.get('fullyQualifiedName', '')
            if module_guid and module_name:
                parts = module_name.split('.')
                if len(parts) > 1:
                    self.modules[module_guid] = '.'.join(parts[:-1])

    def _parse_object(self, obj_element: etree._Element) -> Optional[GeneXusObject]:
        guid = obj_element.get('guid')
        name = obj_element.get('name')
        obj_class = obj_element.get('type')
        
        if not guid or not name:
            return None
        
        obj = GeneXusObject()
        obj.guid = guid
        obj.name = name
        obj.obj_class = obj_class
        obj.type = obj_element.get('type', '')
        obj.description = obj_element.get('description', '')
        obj.module_guid = obj_element.get('moduleGuid', '')
        obj.module_name = self.modules.get(obj.module_guid, '')
        obj.parent = obj_element.get('parent', '')
        obj.parent_type = obj_element.get('parentType', '')
        
        obj.is_transaction = obj_class == '1db606f2-af09-4cf9-a3b5-b481519d28f6'
        
        obj.description = obj.description or obj_element.get('description', '')
        
        fully_qualified = obj_element.get('fullyQualifiedName', '')
        if fully_qualified:
            parts = fully_qualified.split('.')
            if len(parts) > 1:
                obj.module_name = '.'.join(parts[:-1])
        
        self._parse_object_parts(obj_element, obj)
        self._parse_source(obj_element, obj)
        self._parse_rules(obj_element, obj)
        self._parse_conditions(obj_element, obj)
        self._parse_variables(obj_element, obj)
        self._parse_attributes(obj_element, obj)
        self._parse_levels(obj_element, obj)
        self._detect_dependencies(obj)
        self._detect_variable_usage(obj)
        
        return obj

    def _parse_object_parts(self, obj_element: etree._Element, obj: GeneXusObject):
        for part in obj_element.findall('Part'):
            part_type = part.get('type', '')
            source_elem = part.find('Source')
            if source_elem is not None:
                source_text = self._get_source_text(source_elem)
                if source_text:
                    obj.source += source_text + '\n'

    def _get_source_text(self, source_elem: etree._Element) -> str:
        if source_elem.text:
            return source_elem.text.strip()
        for child in source_elem:
            if child.text:
                return child.text.strip()
        return ''

    def _parse_source(self, obj_element: etree._Element, obj: GeneXusObject):
        for part in obj_element.findall('Part'):
            source_elem = part.find('Source')
            if source_elem is not None:
                source_text = self._get_source_text(source_elem)
                if source_text and not obj.source:
                    obj.source = source_text
                elif source_text:
                    obj.source += '\n' + source_text

    def _parse_rules(self, obj_element: etree._Element, obj: GeneXusObject):
        for part in obj_element.findall('Part'):
            source_elem = part.find('Source')
            if source_elem is not None:
                source_text = self._get_source_text(source_elem)
                if source_text:
                    rules = self._extract_rules_from_source(source_text)
                    obj.rules.extend(rules)

    def _extract_rules_from_source(self, source: str) -> list[str]:
        rules = []
        lines = source.split('\n')
        in_rule_section = False
        current_rule = []
        
        for line in lines:
            stripped = line.strip()
            if stripped.startswith('//+') or stripped.startswith('//-'):
                continue
            if stripped.startswith('[web]') or stripped.startswith('[win]'):
                in_rule_section = True
                continue
            if in_rule_section and stripped and not stripped.startswith('//'):
                if stripped.endswith('}'):
                    current_rule.append(stripped)
                    if current_rule:
                        rules.append(' '.join(current_rule).strip())
                    current_rule = []
                    in_rule_section = False
                elif stripped.startswith('parm') or stripped.startswith('noaccept') or \
                     stripped.startswith('error') or stripped.startswith('prompt') or \
                     stripped.startswith('msg') or stripped.startswith('Prompt') or \
                     stripped.startswith('add') or stripped.startswith('call') or \
                     stripped.startswith('new'):
                    rules.append(stripped)
                elif current_rule:
                    current_rule.append(stripped)
                elif stripped:
                    rules.append(stripped)
        
        return rules

    def _parse_conditions(self, obj_element: etree._Element, obj: GeneXusObject):
        pass

    def _parse_variables(self, obj_element: etree._Element, obj: GeneXusObject):
        for part in obj_element.findall('Part'):
            for prop_group in part.findall('.//Properties'):
                for prop in prop_group.findall('Property'):
                    name_elem = prop.find('Name')
                    value_elem = prop.find('Value')
                    if name_elem is not None and name_elem.text:
                        var_name = '&' + name_elem.text
                        var_type = 'VarChar'
                        if value_elem is not None and value_elem.text:
                            if value_elem.text.lower() in ('true', 'false'):
                                var_type = 'Boolean'
                            elif value_elem.text.isdigit():
                                var_type = 'Numeric'
                        obj.variables.append({
                            'name': var_name,
                            'type': var_type,
                            'status': 'DEFINED'
                        })

    def _parse_attributes(self, obj_element: etree._Element, obj: GeneXusObject):
        for part in obj_element.findall('Part'):
            for level in part.findall('Level'):
                level_name = level.get('Name', '')
                level_type = level.get('Type', '')
                level_desc = level.get('Description', '')
                
                level_info = {
                    'name': level_name,
                    'type': level_type,
                    'description': level_desc,
                }
                
                for attr in level.findall('Attribute'):
                    attr_name = attr.text or ''
                    is_key = attr.get('key', 'False') == 'True'
                    is_nullable = attr.get('isNullable', 'False') == 'True'
                    is_redundant = attr.get('isRedundant', 'False') == 'True'
                    
                    obj.attributes.append({
                        'name': attr_name,
                        'is_key': is_key,
                        'is_nullable': is_nullable,
                        'is_redundant': is_redundant,
                        'level': level_name,
                    })
                
                obj.levels.append(level_info)

    def _parse_levels(self, obj_element: etree._Element, obj: GeneXusObject):
        pass

    def _detect_dependencies(self, obj: GeneXusObject):
        if not obj.source:
            return
        
        source = obj.source
        
        patterns = [
            r'\b([A-Z][A-Za-z0-9_]*)\s*\(',
            r'call\s+([A-Z][A-Za-z0-9_]*)',
            r'do\s+([A-Z][A-Za-z0_]*)',
            r'new\s+([A-Z][A-Za-z0-9_]*)',
        ]
        
        found_refs = set()
        
        for pattern in patterns:
            try:
                matches = re.findall(pattern, source)
            except re.error:
                continue
            for match in matches:
                if isinstance(match, tuple):
                    name = match[-1]
                else:
                    name = match
                
                if name and name[0].isupper() and name.lower() not in BUILTIN_KEYWORDS:
                    if name.lower() not in BUILTIN_FUNCTIONS:
                        found_refs.add(name)
        
        obj.dependencies = sorted(found_refs)

    def _detect_variable_usage(self, obj: GeneXusObject):
        if not obj.source:
            return
        
        source = obj.source
        
        lines = source.split('\n')
        cleaned_lines = []
        for line in lines:
            comment_idx = line.find('//')
            if comment_idx >= 0:
                line = line[:comment_idx]
            cleaned_lines.append(line)
        
        cleaned_source = '\n'.join(cleaned_lines)
        
        pattern = r'&([A-Za-z][A-Za-z0-9_]*)'
        
        try:
            matches = re.findall(pattern, cleaned_source)
        except re.error:
            return
        
        var_names = set()
        for match in matches:
            var_name = '&' + match
            var_names.add(var_name)
        
        obj.used_variables = sorted(var_names)


def parse_xml(xml_path: str) -> list[GeneXusObject]:
    parser = GeneXusParser()
    return parser.parse_file(Path(xml_path))