"""Procura segredos nos arquivos versionados sem verificar credenciais na rede."""
import json
import subprocess
import sys


result = subprocess.run(
    [sys.executable, '-m', 'detect_secrets', 'scan', '--no-verify'],
    check=True, capture_output=True, text=True, encoding='utf-8',
)
findings = json.loads(result.stdout)['results']
for filename, matches in findings.items():
    for match in matches:
        print(f"{filename}:{match['line_number']}: {match['type']}")
sys.exit(1 if findings else 0)
