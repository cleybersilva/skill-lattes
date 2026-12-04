"""Atualiza uma copia da planilha sem modificar o arquivo original."""
import argparse
import json
import shutil
import sys
from pathlib import Path

try:
    from openpyxl import load_workbook
except ImportError:
    print("Instale openpyxl: python -m pip install openpyxl", file=sys.stderr)
    raise


ALLOWED_VALUE_TYPES = (str, int, float, bool, type(None))
MAX_CHANGES = 1000


def _valid_cell(cell: str) -> None:
    from openpyxl.utils.cell import coordinate_from_string

    column, row = coordinate_from_string(cell)
    if row < 1:
        raise ValueError(f"Célula inválida: {cell}")


def reconcile(source: Path, output: Path, changes: list[dict]) -> dict:
    if not isinstance(changes, list):
        raise ValueError("O JSON de alterações deve ser uma lista.")
    source = source.resolve()
    output = output.resolve()
    if output.suffix.lower() != ".xlsx":
        raise ValueError("O arquivo de saída deve ser XLSX.")
    if not source.is_file():
        raise ValueError(f"Arquivo XLSX de origem não encontrado: {source}")
    if output == source:
        raise ValueError("A origem não pode ser sobrescrita.")
    if output.exists():
        raise ValueError("Escolha um arquivo de saída novo.")

    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, output)
    workbook = load_workbook(output)
    applied = []
    total = 0
    try:
        for change in changes:
            if total >= MAX_CHANGES:
                raise RuntimeError("Limite de alterações por lote excedido.")
            if not isinstance(change, dict):
                raise ValueError("Cada alteração deve ser um objeto.")
            sheet_name = change.get("sheet")
            cell_name = change.get("cell")
            value = change.get("value")
            if not isinstance(sheet_name, str) or sheet_name not in workbook.sheetnames:
                raise ValueError(f"Aba inexistente: {sheet_name!r}")
            if not isinstance(cell_name, str) or not cell_name.strip():
                raise ValueError("Cada alteração exige uma célula válida.")
            cell_name = cell_name.strip().upper()
            _valid_cell(cell_name)
            if not isinstance(value, ALLOWED_VALUE_TYPES):
                raise ValueError(f"Valor não permitido na célula {cell_name}: {value!r}")
            sheet = workbook[sheet_name]
            before = sheet[cell_name].value
            sheet[cell_name] = value
            applied.append({
                "sheet": sheet_name,
                "cell": cell_name,
                "before": before,
                "after": value,
            })
            total += 1
        workbook.save(output)
    finally:
        workbook.close()
    return {"source": str(source), "output": str(output), "applied": applied}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xlsx", type=Path)
    parser.add_argument("--changes", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not args.changes.is_file():
        parser.error(f"Arquivo de alterações não encontrado: {args.changes}")
    with args.changes.open("r", encoding="utf-8") as source:
        changes = json.load(source)
    report = reconcile(args.xlsx, args.output, changes)
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
