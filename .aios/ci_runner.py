"""Executor portátil do contrato de CI. Copiado para .aios/ci_runner.py."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

STAGES = ("quality", "security", "tests", "build")


def validate(data: dict) -> list[str]:
    errors = []
    if data.get("version") != 1:
        errors.append("version deve ser 1")
    if data.get("provider") not in {"github", "azure"}:
        errors.append("provider deve ser github ou azure")
    commands = data.get("commands", {})
    if not isinstance(commands, dict):
        return errors + ["commands deve ser um objeto"]
    for stage in ("install", *STAGES):
        values = commands.get(stage)
        if not isinstance(values, list) or any(not isinstance(c, str) or not c.strip() for c in values):
            errors.append(f"commands.{stage} deve ser uma lista de comandos não vazios")
        elif stage != "install" and not values:
            errors.append(f"commands.{stage} pendente: defina uma verificação real antes do commit")
    runtimes = data.get("runtimes")
    if not isinstance(runtimes, dict) or not runtimes.get("python"):
        errors.append("runtimes.python é obrigatório para o executor de CI")
    elif any(k not in {"python", "node", "dotnet"} or not isinstance(v, str) or not v.strip()
             for k, v in runtimes.items()):
        errors.append("runtimes aceita python, node e dotnet com versões textuais")
    return errors


def run(root: Path, stage: str) -> int:
    try:
        data = json.loads((root / ".aios/pipeline.json").read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            raise ValueError("contrato deve ser um objeto JSON")
        errors = validate(data)
    except (OSError, ValueError) as exc:
        print(f"Contrato de CI inválido: {exc}", file=sys.stderr)
        return 2
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 2
    if stage == "--check":
        print("Contrato completo. Os comandos ainda precisam de validação na stack real.")
        return 0
    if stage not in STAGES:
        print(f"Stage desconhecido: {stage}", file=sys.stderr)
        return 2
    # Comandos versionados são código do projeto, nunca texto de eventos de PR.
    # bash -e + pipefail interrompe a etapa se qualquer comando/pipeline falhar.
    try:
        for command in [*data["commands"]["install"], *data["commands"][stage]]:
            subprocess.run(["bash", "-e", "-o", "pipefail", "-c", command], cwd=root, check=True)
    except subprocess.CalledProcessError as exc:
        return exc.returncode or 1
    except OSError as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(run(Path(__file__).resolve().parents[1], sys.argv[1] if len(sys.argv) == 2 else "--check"))
