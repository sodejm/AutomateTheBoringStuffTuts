#!/usr/bin/env python3
"""Inventory the Python runtime and detect third-party imports in tracked source."""
import ast
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
BOM = ROOT / 'sbom' / 'cyclonedx.json'
MANIFESTS = {'requirements.txt', 'pyproject.toml', 'Pipfile', 'Pipfile.lock', 'poetry.lock', 'uv.lock', 'setup.py', 'setup.cfg', 'package.json', 'package-lock.json'}


def classify(source, local_modules):
    """Return absolute imported module names; reject unknown dependencies."""
    names = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Import):
            names.update(alias.name.split('.')[0] for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.level == 0 and node.module:
            names.add(node.module.split('.')[0])
    unknown = names - sys.stdlib_module_names - local_modules
    if unknown:
        raise ValueError('Uninventoried imports: ' + ', '.join(sorted(unknown)))
    return names - local_modules


def build():
    tracked = subprocess.check_output(['git', 'ls-files', '-z'], cwd=ROOT).decode().split('\0')
    paths = [Path(p) for p in tracked if p]
    manifests = [str(p) for p in paths if p.name in MANIFESTS or p.name.startswith('requirements') and p.suffix == '.txt']
    if manifests:
        raise ValueError('Dependency manifests require SBOM support: ' + ', '.join(manifests))
    sources = [p for p in paths if p.suffix == '.py']
    local = {p.stem for p in sources} | {p.parts[0] for p in sources if len(p.parts) > 1}
    imports = set()
    for p in sources:
        imports.update(classify((ROOT / p).read_text(encoding='utf-8'), local))
    return {
        'bomFormat': 'CycloneDX', 'specVersion': '1.6', 'version': 1,
        'metadata': {'component': {'type': 'application', 'name': 'AutomateTheBoringStuffTuts'}},
        'components': [{'type': 'framework', 'name': 'Python', 'description': 'Python runtime and standard library; version is not specified by this repository.',
                        'properties': [{'name': 'source:stdlib-import', 'value': n} for n in sorted(imports)]}],
    }


def render():
    return json.dumps(build(), indent=2, ensure_ascii=False) + '\n'


def main():
    if len(sys.argv) != 2 or sys.argv[1] not in ('write', 'check'):
        raise ValueError('Usage: python3 scripts/sbom.py write|check')
    expected = render()
    if sys.argv[1] == 'write':
        BOM.parent.mkdir(exist_ok=True)
        BOM.write_text(expected, encoding='utf-8')
    elif not BOM.exists() or BOM.read_text(encoding='utf-8') != expected:
        raise ValueError('Missing or stale SBOM; run python3 scripts/sbom.py write')
    print('CycloneDX SBOM is current')


if __name__ == '__main__':
    try:
        main()
    except (ValueError, SyntaxError, OSError, subprocess.CalledProcessError) as exc:
        print(exc, file=sys.stderr)
        sys.exit(1)
