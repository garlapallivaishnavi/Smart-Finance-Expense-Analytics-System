import os
from pathlib import Path
from jinja2 import Environment, FileSystemLoader, TemplateSyntaxError

root = Path(__file__).resolve().parent / 'templates'
env = Environment(loader=FileSystemLoader(str(root)), trim_blocks=True, lstrip_blocks=True)
errors = []
for path in root.rglob('*.html'):
    try:
        source = path.read_text(encoding='utf-8')
        env.parse(source)
    except TemplateSyntaxError as e:
        errors.append((path.name, f'{e.message} at line {e.lineno}'))
    except Exception as e:
        errors.append((path.name, f'OTHER: {e}'))

print('FOUND', len(errors), 'ERRORS')
for path, err in errors:
    print(path, '=>', err)
