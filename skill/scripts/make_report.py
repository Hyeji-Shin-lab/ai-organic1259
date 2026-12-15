"""
make_report.py — 마크다운 원고 + 그림 -> 최종 보고서(.docx)

Solar Pro 4 는 본문을 마크다운으로만 작성하면 된다. 이미지 삽입, 표 서식,
글꼴, 캡션 번호, 페이지 수 점검은 이 스크립트가 처리한다.
서식 실수로 가독성 점수가 깎이는 것을 구조적으로 막기 위한 설계다.

지원하는 마크다운 문법
----------------------
  # / ## / ### / ####   제목
  ![캡션](경로)          그림 (자동 번호 + 캡션, 가운데 정렬)
  | a | b |             표 (헤더 구분선 포함)
  - 항목 / 1. 항목       목록
  **굵게** `코드`        인라인 서식
  ---                   구분선

사용법
------
    python make_report.py --md ../../report/report.md \
        --figures-root ../../results \
        --out ../../report/보고서.docx --max-pages 20
"""

from __future__ import annotations

import argparse
import os
import re
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

BODY_FONT = "맑은 고딕"
BODY_SIZE = Pt(10.5)
MAX_IMAGE_WIDTH_IN = 6.0
MAX_IMAGE_HEIGHT_IN = 3.3


def _set_font(run, name=BODY_FONT, size=BODY_SIZE, bold=False, color=None):
    run.font.name = name
    run.font.size = size
    run.bold = bold
    if color:
        run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), name)


INLINE = re.compile(r"(\*\*.+?\*\*|`.+?`)")


def _add_inline(paragraph, text: str, size=BODY_SIZE, bold_all=False):
    """**굵게** 와 `코드` 를 반영하여 run 을 나눠 붙인다."""
    for part in INLINE.split(text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            r = paragraph.add_run(part[2:-2])
            _set_font(r, size=size, bold=True)
        elif part.startswith("`") and part.endswith("`") and len(part) > 2:
            r = paragraph.add_run(part[1:-1])
            _set_font(r, name="Consolas", size=Pt(9),
                      color=RGBColor(0x30, 0x30, 0x30))
        else:
            r = paragraph.add_run(part)
            _set_font(r, size=size, bold=bold_all)


def _fit_image(path: str, max_w: float = MAX_IMAGE_WIDTH_IN,
               max_h: float = MAX_IMAGE_HEIGHT_IN) -> tuple[float, float]:
    """종횡비를 유지하면서 폭·높이 상한에 맞춘 크기(인치)를 돌려준다.

    구조식 한 장이 한 쪽을 다 먹으면 20쪽 제한을 맞출 수 없으므로
    세로 길이에도 상한을 둔다.
    """
    try:
        from PIL import Image
        with Image.open(path) as im:
            w, h = im.size
        if not w or not h:
            return max_w, max_w * 0.5
        ratio = h / w
        width = max_w
        height = width * ratio
        if height > max_h:
            height = max_h
            width = height / ratio
        return round(width, 2), round(height, 2)
    except Exception:
        return max_w, max_w * 0.5


def _resolve_figure(path: str, md_dir: str, roots: list[str]) -> str | None:
    cands = [path, os.path.join(md_dir, path)]
    for root in roots:
        cands.append(os.path.join(root, path))
        cands.append(os.path.join(root, os.path.basename(path)))
    for c in cands:
        if c and os.path.isfile(c):
            return c
    # 마지막 수단: 파일명으로 전체 탐색
    base = os.path.basename(path)
    for root in roots:
        for dirpath, _, files in os.walk(root):
            if base in files:
                return os.path.join(dirpath, base)
    return None


def build(md_path: str, out_path: str, figure_roots: list[str],
          max_pages: int = 20) -> dict:
    with open(md_path, encoding="utf-8") as fh:
        lines = fh.read().splitlines()

    md_dir = os.path.dirname(os.path.abspath(md_path))
    doc = Document()

    section = doc.sections[0]
    section.top_margin = Inches(0.9)
    section.bottom_margin = Inches(0.9)
    section.left_margin = Inches(0.9)
    section.right_margin = Inches(0.9)

    style = doc.styles["Normal"]
    style.font.name = BODY_FONT
    style.font.size = BODY_SIZE
    style.element.rPr.rFonts.set(qn("w:eastAsia"), BODY_FONT)

    stats = {"figures_ok": 0, "figures_missing": [], "tables": 0, "headings": 0}
    fig_no = 0
    table_no = 0
    i = 0

    while i < len(lines):
        line = lines[i].rstrip()

        if not line.strip():
            i += 1
            continue

        if line.strip() == "---":
            p = doc.add_paragraph()
            pr = p._p.get_or_add_pPr()
            bdr = OxmlElement("w:pBdr")
            bottom = OxmlElement("w:bottom")
            bottom.set(qn("w:val"), "single")
            bottom.set(qn("w:sz"), "6")
            bottom.set(qn("w:color"), "BBBBBB")
            bdr.append(bottom)
            pr.append(bdr)
            i += 1
            continue

        # 그림
        m = re.match(r"^!\[(.*?)\]\((.*?)\)\s*$", line.strip())
        if m:
            caption, path = m.group(1), m.group(2)
            resolved = _resolve_figure(path, md_dir, figure_roots)
            if resolved:
                fig_no += 1
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                try:
                    w_in, h_in = _fit_image(resolved)
                    p.add_run().add_picture(resolved, width=Inches(w_in),
                                            height=Inches(h_in))
                    stats["figures_ok"] += 1
                except Exception as exc:                      # noqa: BLE001
                    stats["figures_missing"].append(f"{path} ({exc})")
                    fig_no -= 1
                    i += 1
                    continue
                cap = doc.add_paragraph()
                cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = cap.add_run(f"그림 {fig_no}. {caption}")
                _set_font(r, size=Pt(9), color=RGBColor(0x44, 0x44, 0x44))
            else:
                stats["figures_missing"].append(path)
                p = doc.add_paragraph()
                r = p.add_run(f"[그림 파일을 찾을 수 없습니다: {path}]")
                _set_font(r, size=Pt(9), color=RGBColor(0xC0, 0x00, 0x00))
            i += 1
            continue

        # 제목
        m = re.match(r"^(#{1,4})\s+(.*)$", line)
        if m:
            level, text = len(m.group(1)), m.group(2).strip()
            sizes = {1: Pt(18), 2: Pt(14), 3: Pt(12), 4: Pt(11)}
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(14 if level <= 2 else 8)
            p.paragraph_format.space_after = Pt(5)
            r = p.add_run(text)
            _set_font(r, size=sizes[level], bold=True)
            stats["headings"] += 1
            i += 1
            continue

        # 표
        if line.lstrip().startswith("|") and i + 1 < len(lines) and \
                re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            header = [c.strip() for c in line.strip().strip("|").split("|")]
            rows = []
            j = i + 2
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                rows.append([c.strip() for c in lines[j].strip().strip("|").split("|")])
                j += 1
            table = doc.add_table(rows=1, cols=len(header))
            table.style = "Table Grid"
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            for k, text in enumerate(header):
                cell = table.rows[0].cells[k]
                cell.text = ""
                _add_inline(cell.paragraphs[0], text, size=Pt(9), bold_all=True)
                shd = OxmlElement("w:shd")
                shd.set(qn("w:fill"), "EDEDED")
                cell._tc.get_or_add_tcPr().append(shd)
            for row in rows:
                cells = table.add_row().cells
                for k in range(min(len(row), len(header))):
                    cells[k].text = ""
                    _add_inline(cells[k].paragraphs[0], row[k], size=Pt(9))
            table_no += 1
            stats["tables"] += 1
            i = j
            continue

        # 목록
        m = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", line)
        if m:
            indent, marker, text = m.group(1), m.group(2), m.group(3)
            style_name = "List Bullet" if marker in ("-", "*") else "List Number"
            try:
                p = doc.add_paragraph(style=style_name)
            except KeyError:
                p = doc.add_paragraph()
                text = f"• {text}"
            p.paragraph_format.left_indent = Inches(0.25 + 0.25 * (len(indent) // 2))
            p.paragraph_format.space_after = Pt(2)
            _add_inline(p, text)
            i += 1
            continue

        # 일반 문단
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(6)
        p.paragraph_format.line_spacing = 1.4
        _add_inline(p, line.strip())
        i += 1

    stats["figure_count"] = fig_no
    stats["estimated_pages"] = _estimate_pages(lines, fig_no, stats["tables"])
    stats.update(getattr(_estimate_pages, "last", {}))
    stats["max_pages"] = max_pages
    stats["over_limit"] = stats["estimated_pages"] > max_pages

    os.makedirs(os.path.dirname(os.path.abspath(out_path)) or ".", exist_ok=True)
    doc.save(out_path)
    stats["saved"] = True

    # 생성할 때마다 원고를 보관한다. Solar 가 쓸 때마다 결과가 달라지므로,
    # 좋은 판본이 다음 실행에 덮어써져 사라지는 일을 막는다.
    try:
        import datetime
        import shutil
        # 원고가 있는 폴더 기준으로 보관한다(출력 경로는 임시일 수 있다).
        vdir = os.path.join(os.path.dirname(os.path.abspath(md_path)), "versions")
        os.makedirs(vdir, exist_ok=True)
        stamp = datetime.datetime.now().strftime("%m%d_%H%M")
        tag = "%s_%d쪽_그림%d_표%d행" % (stamp, stats["estimated_pages"],
                                      stats["figure_count"],
                                      stats.get("table_rows", 0))
        shutil.copy2(md_path, os.path.join(vdir, tag + ".md"))
        shutil.copy2(out_path, os.path.join(vdir, tag + ".docx"))
        stats["archived"] = tag
        stats["archive_dir"] = vdir
    except Exception as exc:
        stats["archive_error"] = str(exc)[:120]

    return stats


def _estimate_pages(lines, figures: int, tables: int) -> int:
    """대략적인 페이지 수 추정 (제출 전 점검용).

    실측 보정값이다. 본문 20,650자 + 표 269행 + 그림 3장인 원고가 실제로
    34쪽이었다. 표는 개수가 아니라 **행 수**로 세야 한다. 표 개수로 세면
    34쪽짜리를 13쪽으로 잘못 추정한다.
    """
    text_chars = 0
    table_rows = 0
    for l in lines:
        t = l.strip()
        if t.startswith("!["):
            continue
        if t.startswith("|"):
            # 구분선(|---|---|)은 행으로 세지 않는다
            if not re.fullmatch(r"\|[\s:|-]+\|?", t):
                table_rows += 1
            continue
        text_chars += len(l)

    pages = text_chars / 1700 + figures * 0.34 + table_rows * 0.078
    _estimate_pages.last = {"text_chars": text_chars, "table_rows": table_rows}
    return max(1, round(pages + 0.5))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", required=True, help="보고서 마크다운 원고 경로")
    ap.add_argument("--out", required=True, help="출력 .docx 경로")
    ap.add_argument("--figures-root", action="append", default=[],
                    help="그림을 찾을 기준 폴더 (여러 번 지정 가능)")
    ap.add_argument("--max-pages", type=int, default=20)
    args = ap.parse_args()

    roots = args.figures_root or ["results", "../../results"]
    roots = [os.path.abspath(r) for r in roots if os.path.isdir(r)]

    stats = build(args.md, args.out, roots, args.max_pages)

    if stats["over_limit"]:
        over = stats["estimated_pages"] - stats["max_pages"]
        rows = stats.get("table_rows", 0)
        print("=" * 64)
        print("  분량 초과 - 이대로 제출할 수 없습니다")
        print("=" * 64)
        print()
        print("  예상 분량 : 약 %d쪽" % stats["estimated_pages"])
        print("  제출 상한 : %d쪽" % stats["max_pages"])
        print("  줄일 분량 : 약 %d쪽" % over)
        print()
        print("  현재 원고 구성")
        print("    본문 %s자  → 약 %.1f쪽" % (
            format(stats.get("text_chars", 0), ","), stats.get("text_chars", 0) / 1700))
        print("    표 %d행      → 약 %.1f쪽" % (rows, rows * 0.078))
        print("    그림 %d장    → 약 %.1f쪽" % (
            stats["figure_count"], stats["figure_count"] * 0.34))
        print()
        print("  무엇을 줄여야 하는가 (둘 중 하나로 %d쪽을 만들 것)" % over)
        print("    - 표에서 %d행을 줄인다" % round(over / 0.078))
        print("    - 또는 본문에서 %s자를 줄인다" % format(round(over * 1700), ","))
        print("    그림은 줄이지 않는다. 가독성 배점이 걸려 있다.")
        print()
        print("  원고(%s)를 줄여 다시 실행하십시오." % args.md)
        print("  글꼴이나 여백을 줄여서 맞추지 마십시오.")
        print()

    print(f"생성 완료: {args.out}")
    if stats.get("archived"):
        rel = os.path.relpath(stats.get("archive_dir", ""), os.getcwd())
        print(f"  판본 보관: {rel}{os.sep}{stats['archived']}.docx")
        print("  (실행할 때마다 글이 달라지므로 판본을 남긴다. 마음에 드는 판본은")
        print("   그 폴더에서 찾아 쓰면 된다.)")
    print(f"  제목 {stats['headings']}개 · 그림 {stats['figure_count']}개 · 표 {stats['tables']}개")
    print(f"  예상 분량: 약 {stats['estimated_pages']}쪽 (상한 {stats['max_pages']}쪽)")
    if stats["figures_missing"]:
        print("  [경고] 찾지 못한 그림:")
        for f in stats["figures_missing"]:
            print(f"    - {f}")

        sys.exit(2)


if __name__ == "__main__":
    main()
