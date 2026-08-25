"""
Benchmark aislado: PDF de horario -> imagen por pagina -> Qwen2.5-VL-3B-Instruct -> JSON.

Uso:
    python main.py input/Semestre1_GII.pdf
"""

import json
import sys
import time
from pathlib import Path

from pdf_renderer import open_pdf, render_page
from prompts import build_prompt
from pydantic import ValidationError
from qwen_extractor import extract_page, load_model
from schemas import PageResult

INPUT_DEFAULT = Path("input/Semestre1_GII.pdf")
OUTPUT_DIR = Path("output")


def strip_code_fences(text: str) -> str:
    text = text.strip()
    if text.startswith("```"):
        lines = text.splitlines()
        lines = lines[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        text = "\n".join(lines)
    return text.strip()


def procesar_pagina(model, processor, doc, page_index: int, total: int) -> dict:
    page_num = page_index + 1
    print(f"Pagina {page_num}/{total}")

    print("Renderizando pagina...")
    image = render_page(doc, page_index, zoom=2.0)

    prompt = build_prompt()
    print("Ejecutando Qwen...")
    t0 = time.time()
    raw_text = extract_page(model, processor, image, prompt)
    elapsed = time.time() - t0
    print(f"Tiempo inferencia: {elapsed:.1f} segundos")

    cleaned = strip_code_fences(raw_text)

    try:
        data = json.loads(cleaned)
        data["page"] = page_num
        page_result = PageResult(**data)
        n_sessions = len(page_result.sessions)
        print(f"Sesiones detectadas: {n_sessions}")
        print("JSON valido: si")
        return page_result.model_dump()
    except (json.JSONDecodeError, ValidationError, TypeError) as e:
        print("Sesiones detectadas: 0")
        print(f"JSON valido: no ({e})")
        raw_path = OUTPUT_DIR / f"raw_page_{page_num}.txt"
        raw_path.write_text(raw_text, encoding="utf-8")
        print(f"Respuesta cruda guardada en: {raw_path}")
        return {"page": page_num, "error": str(e), "raw_output_file": str(raw_path)}


def main():
    pdf_path = Path(sys.argv[1]) if len(sys.argv) > 1 else INPUT_DEFAULT
    OUTPUT_DIR.mkdir(exist_ok=True)

    print(f"Procesando PDF: {pdf_path}")
    doc = open_pdf(pdf_path)
    total = doc.page_count

    print("Cargando modelo Qwen2.5-VL-3B-Instruct (puede tardar varios minutos)...")
    model, processor = load_model()

    resultados = []
    for page_index in range(total):
        resultados.append(procesar_pagina(model, processor, doc, page_index, total))

    doc.close()

    output_path = OUTPUT_DIR / "result.json"
    output_path.write_text(
        json.dumps(resultados, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"\nResultado guardado en: {output_path}")


if __name__ == "__main__":
    main()
