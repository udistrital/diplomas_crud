"""Genera catálogo Swagger de rutas HTTP registradas en routers/router.go."""
import json
import re
from pathlib import Path

import yaml

root = Path(__file__).resolve().parents[1]
paths = {}
resource = ''
for line in (root / 'routers/router.go').read_text().splitlines():
    namespace = re.search(r'NSNamespace\("([^"]+)"', line)
    if namespace:
        resource = namespace[1]
    route = re.search(r'NSRouter\("([^"]+)", &controllers\.(\w+)\{\}, "([^"]+)"', line)
    if not route:
        continue
    path = re.sub(r':(\w+)', r'{\1}', resource + route[1])
    operations = paths.setdefault(path, {})
    for mapping in route[3].split(';'):
        method, action = mapping.split(':')
        parameters = [{'name': name, 'in': 'path', 'required': True, 'type': 'integer', 'format': 'int64'}
                      for name in re.findall(r'\{(\w+)\}', path)]
        if method in ('post', 'put') and action != 'EnsureRegistroGrado':
            parameters.append({'name': 'body', 'in': 'body', 'required': True, 'schema': {'type': 'object'},
                               'description': 'Objeto JSON correspondiente a la operación del recurso.'})
        if action == 'GetAll':
            parameters.append({'name': 'query', 'in': 'query', 'type': 'string', 'description': 'Filtros de consulta.'})
        operations[method] = {
            'tags': [resource.lstrip('/')], 'operationId': route[2] + '_' + action,
            'summary': action + ' ' + resource.lstrip('/'), 'parameters': parameters,
            'responses': {('201' if action == 'Post' else '200'): {'description': 'Operación exitosa.'}},
        }
spec = {'swagger': '2.0', 'info': {'title': 'diplomas_crud', 'version': '1.0.0',
        'description': 'Catálogo de rutas registradas. Los cuerpos se documentan como objetos JSON sin detallar campos.'},
        'basePath': '/v1', 'consumes': ['application/json'], 'produces': ['application/json'], 'paths': paths}
(root / 'swagger/swagger.json').write_text(json.dumps(spec, ensure_ascii=False, indent=2) + '\n')
(root / 'swagger/swagger.yml').write_text(yaml.safe_dump(spec, allow_unicode=True, sort_keys=False))
print(f'Swagger generado: {len(paths)} rutas.')
