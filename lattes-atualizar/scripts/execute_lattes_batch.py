"""Orquestra execução, verificação e reconciliação de um lote aprovado."""
import argparse
import json
import shutil
import sys
from pathlib import Path

try:
    from openpyxl import load_workbook
except ImportError:
    load_workbook = None


ALLOWED_VALUE_TYPES = (str, int, float, bool, type(None))
MAX_CHANGES = 1000


def _valid_cell(cell: str) -> None:
    from openpyxl.utils.cell import coordinate_from_string

    column, row = coordinate_from_string(cell)
    if row < 1:
        raise ValueError(f"Célula inválida: {cell}")


def reconcile_verified(source: Path, output: Path, verified_items: list[dict]) -> dict:
    if load_workbook is None:
        raise RuntimeError("Instale openpyxl.")
    if not isinstance(verified_items, list):
        raise ValueError("verified_items deve ser uma lista.")
    source = source.resolve()
    output = output.resolve()
    if output.suffix.lower() != ".xlsx":
        raise ValueError("O arquivo de saída deve ser XLSX.")
    if output.exists() or output == source:
        raise ValueError("Escolha uma cópia XLSX nova.")
    if not source.is_file():
        raise FileNotFoundError(f"Planilha origem não encontrada: {source}")

    shutil.copy2(source, output)
    workbook = load_workbook(output)
    changes = []
    total = 0
    try:
        for item in verified_items:
            if not isinstance(item, dict) or item.get("state") != "verificado":
                continue
            for change in item.get("xlsx_changes", []):
                if total >= MAX_CHANGES:
                    raise RuntimeError("Limite de alterações por lote excedido.")
                if not isinstance(change, dict):
                    raise ValueError("Cada xlsx_change deve ser um objeto.")
                sheet_name = change.get("sheet")
                cell = change.get("cell")
                value = change.get("value")
                if not isinstance(sheet_name, str) or sheet_name not in workbook.sheetnames:
                    raise ValueError(f"Planilha inválida ou inexistente: {sheet_name!r}")
                if not isinstance(cell, str):
                    raise ValueError(f"Célula inválida: {cell!r}")
                _valid_cell(cell)
                if not isinstance(value, ALLOWED_VALUE_TYPES):
                    raise ValueError(f"Valor não permitido na célula {cell}: {value!r}")
                sheet = workbook[sheet_name]
                before = sheet[cell].value
                sheet[cell] = value
                changes.append({
                    "sheet": sheet_name,
                    "cell": cell,
                    "before": before,
                    "after": value,
                    "key": item.get("key"),
                })
                total += 1
        workbook.save(output)
    finally:
        workbook.close()
    return {"output": str(output), "changes": changes}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("execution_report", type=Path)
    parser.add_argument("--xlsx", type=Path)
    parser.add_argument("--xlsx-output", type=Path)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    report = json.loads(args.execution_report.read_text(encoding="utf-8"))
    verified = report.get("results", [])
    reconciliation = None
    if args.xlsx:
        if not args.xlsx_output:
            parser.error("--xlsx-output é obrigatório com --xlsx.")
        reconciliation = reconcile_verified(args.xlsx, args.xlsx_output, verified)
    final = {
        "schema": "lattes-batch-report-v1",
        "execution": report,
        "reconciliation": reconciliation,
    }
    if args.output.exists():
        parser.error("Escolha um arquivo de relatório novo.")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(final, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(final, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
