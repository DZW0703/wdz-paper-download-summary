#!/usr/bin/env python3
"""Build the detailed and concise DOCX pair from one structured paper record."""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Mm, Pt, RGBColor


DETAILED_REQUIRED = [
    "研究背景",
    "现有限制/问题",
    "所提出的方法",
    "方法如何解决上述问题",
    "主要实验与结果",
    "局限性与可借鉴点",
    "关键词/术语表",
    "证据锚点",
]


def set_east_asia(run_or_style: Any, name: str) -> None:
    rpr = run_or_style._element.get_or_add_rPr()
    rfonts = rpr.rFonts
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:eastAsia"), name)


def set_cell_shading(cell: Any, fill: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = tc_pr.find(qn("w:shd"))
    if shd is None:
        shd = OxmlElement("w:shd")
        tc_pr.append(shd)
    shd.set(qn("w:fill"), fill)


def remove_paragraph_border(style: Any) -> None:
    ppr = style._element.get_or_add_pPr()
    border = ppr.find(qn("w:pBdr"))
    if border is not None:
        ppr.remove(border)


def configure_page(doc: Document, concise: bool) -> None:
    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.top_margin = Inches(1)
    section.bottom_margin = Inches(1)
    section.left_margin = Inches(1.25 if concise else 1)
    section.right_margin = Inches(1.25 if concise else 1)


def configure_detailed_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(11)
    set_east_asia(normal, "等线")
    normal.paragraph_format.line_spacing = 1.25
    normal.paragraph_format.space_after = Pt(6)

    title = doc.styles["Title"]
    title.font.name = "Aptos Display"
    title.font.size = Pt(16)
    title.font.bold = True
    title.font.color.rgb = RGBColor(0, 0, 0)
    set_east_asia(title, "等线")
    title.paragraph_format.space_after = Pt(11)
    remove_paragraph_border(title)

    specs = {
        "Heading 1": (16, "2E74B5", 9, 5),
        "Heading 2": (13, "2E74B5", 8, 4),
        "Heading 3": (12, "1F4D78", 7, 3),
    }
    for name, (size, color, before, after) in specs.items():
        style = doc.styles[name]
        style.font.name = "Aptos Display"
        style.font.size = Pt(size)
        style.font.color.rgb = RGBColor.from_string(color)
        set_east_asia(style, "等线")
        style.paragraph_format.space_before = Pt(before)
        style.paragraph_format.space_after = Pt(after)
        style.paragraph_format.keep_with_next = True


def configure_concise_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Aptos"
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor(0, 0, 0)
    set_east_asia(normal, "等线")
    normal.paragraph_format.line_spacing = 1.5
    normal.paragraph_format.space_after = Pt(5)


def add_labeled_text(paragraph: Any, label: str | None, text: str) -> None:
    if label:
        lead = paragraph.add_run(label.rstrip("：: ") + "：")
        lead.bold = True
        lead.font.name = "Aptos"
        set_east_asia(lead, "等线")
    body = paragraph.add_run(text)
    body.font.name = "Aptos"
    set_east_asia(body, "等线")


def add_table(doc: Document, block: dict[str, Any]) -> None:
    headers = [str(value) for value in block.get("headers", [])]
    rows = block.get("rows", [])
    if not headers:
        raise ValueError("Table block requires non-empty headers")
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.autofit = False
    usable_width = 6.27
    column_width = Inches(usable_width / len(headers))
    table_pr = table._tbl.tblPr
    layout = table_pr.find(qn("w:tblLayout"))
    if layout is None:
        layout = OxmlElement("w:tblLayout")
        table_pr.append(layout)
    layout.set(qn("w:type"), "fixed")
    for index, value in enumerate(headers):
        cell = table.rows[0].cells[index]
        cell.width = column_width
        cell.text = value
        set_cell_shading(cell, "D9EAF7")
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.size = Pt(10)
            set_east_asia(run, "等线")
    for row_values in rows:
        row = table.add_row()
        for index, value in enumerate(row_values[: len(headers)]):
            row.cells[index].width = column_width
            row.cells[index].text = str(value)
            for run in row.cells[index].paragraphs[0].runs:
                run.font.size = Pt(10)
                set_east_asia(run, "等线")


def add_image(doc: Document, block: dict[str, Any]) -> None:
    raw_path = str(block.get("path", "")).strip()
    if not raw_path:
        return
    image_path = Path(raw_path)
    if not image_path.is_file():
        raise FileNotFoundError(f"Image not found: {image_path}")
    paragraph = doc.add_paragraph()
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    width = float(block.get("width_inches", 6.0))
    paragraph.add_run().add_picture(str(image_path), width=Inches(width))
    caption = str(block.get("caption", "")).strip()
    if caption:
        cap = doc.add_paragraph(caption)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in cap.runs:
            run.italic = True
            run.font.size = Pt(9)
            set_east_asia(run, "等线")


def add_blocks(doc: Document, blocks: list[dict[str, Any]], concise: bool) -> None:
    for block in blocks:
        kind = block.get("type", "paragraph")
        if kind == "subheading":
            text = str(block.get("text", "")).strip()
            if not text:
                continue
            if concise:
                paragraph = doc.add_paragraph()
                run = paragraph.add_run(text)
                run.bold = True
                run.font.size = Pt(11.5)
                set_east_asia(run, "等线")
                paragraph.paragraph_format.space_before = Pt(7)
                paragraph.paragraph_format.keep_with_next = True
            else:
                level = max(2, min(3, int(block.get("level", 2))))
                doc.add_paragraph(text, style=f"Heading {level}")
        elif kind in {"bullet", "number"}:
            style = "List Bullet" if kind == "bullet" else "List Number"
            paragraph = doc.add_paragraph(style=style)
            add_labeled_text(paragraph, block.get("label"), str(block.get("text", "")))
        elif kind == "table":
            add_table(doc, block)
        elif kind == "image":
            add_image(doc, block)
        elif kind == "paragraph":
            paragraph = doc.add_paragraph()
            add_labeled_text(paragraph, block.get("label"), str(block.get("text", "")))
            if concise and not block.get("label"):
                paragraph.paragraph_format.first_line_indent = Inches(0.29)
        else:
            raise ValueError(f"Unsupported block type: {kind}")


def validate_record(record: dict[str, Any]) -> None:
    for field in ["paper_stem", "short_name", "pdf_path", "metadata", "one_sentence"]:
        if field not in record or record[field] in (None, "", {}):
            raise ValueError(f"Missing required field: {field}")
    if re.search(r'[<>:"/\\|?*]', str(record["paper_stem"])):
        raise ValueError("paper_stem contains Windows-invalid filename characters")
    detailed_titles = [section.get("title") for section in record.get("detailed_sections", [])]
    missing = [title for title in DETAILED_REQUIRED if title not in detailed_titles]
    if missing:
        raise ValueError(f"Missing detailed sections: {missing}")
    concise_titles = [str(section.get("title", "")) for section in record.get("concise_sections", [])]
    for prefix in ["1.现有限制", "2.方法概括", "3.实验", "4.局限性/可借鉴点"]:
        if not any(title.startswith(prefix) for title in concise_titles):
            raise ValueError(f"Missing concise section starting with: {prefix}")


def build_detailed(record: dict[str, Any], output: Path) -> None:
    doc = Document()
    configure_page(doc, concise=False)
    configure_detailed_styles(doc)
    doc.add_paragraph(str(record["paper_stem"]), style="Title")
    source = doc.add_paragraph()
    run = source.add_run(f"来源PDF: {record['pdf_path']}")
    run.italic = True
    run.font.size = Pt(10)
    set_east_asia(run, "等线")
    stats = doc.add_paragraph()
    stats_run = stats.add_run(
        f"抽取页数估计: {record.get('page_count', '未报告')}; "
        f"抽取字符数: {record.get('extracted_char_count', '未报告')}"
    )
    stats_run.italic = True
    stats_run.font.size = Pt(10)
    set_east_asia(stats_run, "等线")

    doc.add_paragraph("标题与基本信息", style="Heading 1")
    for label, value in record["metadata"].items():
        paragraph = doc.add_paragraph()
        add_labeled_text(paragraph, str(label), str(value))

    doc.add_paragraph("一句话概括", style="Heading 1")
    doc.add_paragraph(str(record["one_sentence"]))
    for section in record["detailed_sections"]:
        doc.add_paragraph(str(section["title"]), style="Heading 1")
        add_blocks(doc, section.get("blocks", []), concise=False)
    doc.save(output)


def build_concise(record: dict[str, Any], output: Path) -> None:
    doc = Document()
    configure_page(doc, concise=True)
    configure_concise_styles(doc)
    title = doc.add_paragraph()
    title_run = title.add_run(f"一.{record['short_name']}")
    title_run.bold = True
    title_run.font.size = Pt(12)
    set_east_asia(title_run, "等线")
    title.paragraph_format.space_after = Pt(7)
    for section in record["concise_sections"]:
        heading = doc.add_paragraph()
        run = heading.add_run(str(section["title"]))
        run.bold = True
        run.font.size = Pt(11.5)
        set_east_asia(run, "等线")
        heading.paragraph_format.space_before = Pt(7)
        heading.paragraph_format.keep_with_next = True
        add_blocks(doc, section.get("blocks", []), concise=True)
    doc.save(output)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("record", help="UTF-8 JSON paper record")
    parser.add_argument("--output-dir", required=True)
    args = parser.parse_args()

    record_path = Path(args.record)
    output_dir = Path(args.output_dir)
    if not record_path.is_file():
        parser.error(f"Record not found: {record_path}")
    record = json.loads(record_path.read_text(encoding="utf-8"))
    validate_record(record)
    output_dir.mkdir(parents=True, exist_ok=True)
    stem = str(record["paper_stem"])
    detailed = output_dir / f"{stem}.docx"
    concise = output_dir / f"总结_{stem}.docx"
    build_detailed(record, detailed)
    build_concise(record, concise)
    print(json.dumps({"detailed": str(detailed), "concise": str(concise)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
