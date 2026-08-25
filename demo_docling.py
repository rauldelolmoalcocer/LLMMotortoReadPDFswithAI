"""
Demo Docling: PDF de horario -> JSON estructural (docling) -> JSON normalizado.

Uso:
    python demo_docling.py pdfs/Semestre1_GII.pdf
"""

import json
import sys
from pathlib import Path

from docling.document_converter import DocumentConverter

OUTPUT_DIR = Path("output")


def convertir_pdf(pdf_path: Path) -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)

    converter = DocumentConverter()
    result = converter.convert(str(pdf_path))
    doc = result.document

    # 1) Markdown para inspección humana rápida
    md_path = OUTPUT_DIR / f"{pdf_path.stem}.md"
    md_path.write_text(doc.export_to_markdown(), encoding="utf-8")
    print(f"Markdown guardado en: {md_path}")

    # 2) JSON estructural crudo de Docling (texto, tablas, layout)
    raw_json_path = OUTPUT_DIR / f"{pdf_path.stem}.docling.json"
    raw_json_path.write_text(
        json.dumps(doc.export_to_dict(), ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"JSON estructural (Docling) guardado en: {raw_json_path}")

    # 3) Cuántas tablas detectó y su forma
    print(f"\nTablas detectadas: {len(doc.tables)}")
    for i, table in enumerate(doc.tables):
        n_rows = table.data.num_rows
        n_cols = table.data.num_cols
        print(f"  Tabla {i}: {n_rows} filas x {n_cols} columnas")


if __name__ == "__main__":
    pdf_arg = sys.argv[1] if len(sys.argv) > 1 else "pdfs/Semestre1_GII.pdf"
    convertir_pdf(Path(pdf_arg))
