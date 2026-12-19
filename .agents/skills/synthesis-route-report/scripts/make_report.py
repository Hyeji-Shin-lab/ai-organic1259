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
        --out ../../report/보고서.docx --max-pages 25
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
BODY_PT = 10.5          # 기본 본문 크기(pt). 자동 맞춤 시 줄어든다.
BODY_SIZE = Pt(BODY_PT)
# 8pt 까지 내려가면 읽기 어렵다. 담당 교수가 "쪽수를 조금 넘더라도 내용이
# 빠지지 않고 읽기 좋은 쪽" 을 더 높게 평가한다고 밝혔으므로 9pt 를 하한으로 둔다.
FIT_STEPS = [10.5, 10.0, 9.5, 9.0]   # 상한을 넘을 때 차례로 시도할 크기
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
        lines = clean_lines(fh.read().splitlines())

    # 20쪽을 넘으면 본문 글꼴을 한 단계씩 줄여 맞춘다. 공지에 글꼴 크기
    # 제한은 없으므로, 내용을 깎는 것보다 이쪽이 낫다. 다만 9pt 미만으로는
    # 내려가지 않는다(가독성 배점).
    _figs = sum(1 for l in lines if l.strip().startswith("!["))
    _pt, _fits = fit_body_pt(lines, _figs, max_pages)
    set_body_pt(_pt)
    if _pt != FIT_STEPS[0]:
        print("  본문 글꼴을 %.1fpt 로 줄여 %d쪽에 맞췄습니다 (기본 %.1fpt)."
              % (_pt, max_pages, FIT_STEPS[0]))
        if not _fits:
            print("  [주의] %.1fpt 로도 상한을 넘습니다. 내용을 줄여야 합니다." % _pt)

    md_dir = os.path.dirname(os.path.abspath(md_path))
    doc = Document()

    section = doc.sections[0]
    section.top_margin = Inches(0.9)
    section.bottom_margin = Inches(0.9)
    section.left_margin = Inches(0.9)
    section.right_margin = Inches(0.9)

    style = doc.styles["Normal"]
    style.font.name = BODY_FONT
    style.font.size = Pt(BODY_PT)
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
    stats["estimated_pages"] = estimate_pages_at(lines, fig_no, BODY_PT)
    stats.update(getattr(_estimate_pages, "last", {}))
    stats["max_pages"] = max_pages
    stats["body_pt"] = BODY_PT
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
        base = os.path.dirname(os.path.abspath(md_path))
        if os.path.basename(base) == "versions":
            vdir = base              # 이미 판본 폴더 안이면 더 내려가지 않는다
        else:
            vdir = os.path.join(base, "versions")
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



# 절별 예산. BRIEF.md 의 분량 배분표와 같아야 한다.
SECTION_BUDGET = {
    "1": (700, 0, 0), "2": (1200, 10, 3), "3": (1900, 20, 6), "4": (1600, 20, 0),
    "5": (1400, 12, 0), "6": (1300, 12, 0), "7": (1600, 12, 0), "8": (1000, 14, 2),
    "9": (800, 10, 0), "10": (0, 10, 0), "11": (1500, 0, 0),
}


def section_report(md_path):
    """절별로 본문 글자·표 행·그림 수를 세어 예산과 대조한다."""
    import re as _re
    cur = None
    acc = {}
    for line in open(md_path, encoding="utf-8"):
        t = line.strip()
        m = _re.match(r"^##\s+(\d+)\.", t)
        if m:
            cur = m.group(1)
            acc.setdefault(cur, [0, 0, 0])
            continue
        if cur is None:
            continue
        if t.startswith("!["):
            acc[cur][2] += 1
        elif t.startswith("|"):
            if not _re.fullmatch(r"\|[\s:|-]+\|?", t):
                acc[cur][1] += 1
        else:
            acc[cur][0] += len(line)
    return acc


def print_section_report(md_path):
    acc = section_report(md_path)
    if not acc:
        return
    print("  절별 예산 대조 (본문자 / 표행 / 그림)")
    print("  %-4s %-22s %-22s %s" % ("절", "본문", "표", "그림"))
    worst = []
    for k in sorted(acc, key=lambda x: int(x)):
        tc, rows, figs = acc[k]
        bt, br, bf = SECTION_BUDGET.get(k, (0, 0, 0))
        dt, dr, df = tc - bt, rows - br, figs - bf
        f = lambda d: ("%+d" % d) if d else "OK"
        print("  %-4s %-22s %-22s %s" % (
            k + "절",
            "%s / %s  %s" % (format(tc, ","), format(bt, ","), f(dt)),
            "%d / %d  %s" % (rows, br, f(dr)),
            "%d / %d  %s" % (figs, bf, f(df))))
        if dt > 300:
            worst.append((dt, k))
    if worst:
        worst.sort(reverse=True)
        print()
        print("  본문이 가장 많이 넘친 절: " + ", ".join(
            "%s절(+%s자)" % (k, format(d, ",")) for d, k in worst[:3]))
        print("  그 절부터 줄인다. 표를 먼저 쓰고 본문은 표가 보여주지 못하는")
        print("  해석만 남긴다.")
    print()



# 보이지 않는 문자. 모델이 끼워 넣는 일이 있는데, 눈에 안 보이면서
# 복사·검색·줄바꿈을 망가뜨린다. 변환할 때 지운다.
INVISIBLE = dict.fromkeys(map(ord, "\u00ad\u200b\u200c\u200d\ufeff\u2060"), None)

# 그림 앞뒤에 따로 쓴 캡션 문단. 변환기가 그림 아래에 캡션을 자동으로
# 붙이므로 그대로 두면 캡션이 두 번 나온다.
MANUAL_CAPTION = re.compile(r"^\s*\*{0,2}\s*(그림|표)\s*\d+\s*[.:·]\s*.*?\*{0,2}\s*$")


MOL_TAG = re.compile(r"\s*\(\s*mol_\d+\s*\)")
BARE_MOL = re.compile(r"\bmol_0*(\d+)\b(?!\s*\.)")
CELL_PATH = re.compile(r"^[\w./\\-]+\.(png|jpg|jpeg|svg)$", re.I)


TYPO_FIXES = {"ASKOOS": "ASKCOS", "ASKCOS v2에는": "ASKCOS v2에는",
              "CKD4": "CDK4", "택ane": "택산"}
GUIDE_RE = re.compile(
    r"(쓰지 않는다|쓰지 말 것|쓰지 마라"
    r"|서술하지 않는다|서술하지 말 것|서술하지 마라"
    r"|단정하지 않는다|단정하지 말 것|단정하지 마라"
    r"|적지 않는다|적지 말 것|옮겨 적지"
    r"|작성자에게"
    r"|쓸 수 있는 것은.{0,40}사실뿐이다)"
)
GUIDE_LEAD = re.compile(
    r"^\s*(해석할 때 쓸 사실은 다음과 같다\.?"
    r"|이 결과에서 확인된 것은 다음 네 가지다\.?"
    r"|반드시 함께 적을 한계\s*[:：]"
    r"|이 비교에는 다음 한계가 있다\.?)\s*"
)
SENT = re.compile(r"(?<=[.!?])\s+|(?<=다\.)\s*")


def drop_guidance(lines):
    """자료의 작성 안내문이 본문에 베껴진 경우 문장 단위로 걷어낸다.

    안내문은 보고서의 내용이 아니라 작성자에게 주는 말이다. 지시만으로는
    막히지 않는다. 추론 강도를 올리면 명령문을 평서문으로 바꾸어
    ("쓰지 말 것" -> "쓰지 않는다") 본문에 섞어 넣으므로 두 형태를 모두 본다.
    표와 그림 줄은 건드리지 않는다.
    """
    out, dropped = [], 0
    for ln in lines:
        raw = ln.strip()
        if not raw or raw.startswith(("|", "#", "![", "```", ">")):
            out.append(ln); continue
        text = GUIDE_LEAD.sub("", ln)
        if text != ln:
            dropped += 1
        parts = [x for x in SENT.split(text) if x is not None]
        keep = [x for x in parts if not GUIDE_RE.search(x)]
        dropped += len(parts) - len(keep)
        joined = " ".join(p.strip() for p in keep if p.strip())
        if joined:
            out.append(joined)
        elif not parts:
            out.append(ln)
    if dropped:
        print(f"  (자료의 작성 안내문이 섞인 문장 {dropped}개를 자동으로 제거했습니다)")
    return out


def strip_internal(line):
    """보고서에 나가면 안 되는 내부 표기를 지운다.

    - 분자 이름 뒤에 붙은 (mol_07) 같은 내부 식별자
    - 표 칸에 그대로 들어간 그림 파일 경로

    자료에는 어느 분자인지 알 수 있도록 식별자를 병기해 두었으나,
    보고서 본문에 그대로 나가면 안 된다. 지시만으로는 막히지 않아
    (추론 강도를 올리면 그대로 옮겨 적는다) 여기서 결정론적으로 지운다.
    """
    for bad, good in TYPO_FIXES.items():
        if bad != good:
            line = line.replace(bad, good)
    line = MOL_TAG.sub("", line)
    # 괄호 없이 홀로 남은 내부 식별자도 지운다. 그림 줄은 건드리지 않는다.
    if not line.lstrip().startswith("![") and "](" not in line:
        line = BARE_MOL.sub(lambda m: "중간체 %s" % int(m.group(1)), line)
    return line


def _cells(line):
    raw = line.strip()
    if raw.startswith("|"):
        raw = raw[1:]
    if raw.endswith("|"):
        raw = raw[:-1]
    return raw.split("|")


def _is_path(text):
    return bool(CELL_PATH.match(text.strip().strip("`").strip()))


def drop_path_columns(lines):
    """표에서 그림 파일 경로만 들어 있는 열을 통째로 지운다.

    자료에는 어느 그림을 어디에 넣을지 알 수 있도록 경로를 적어 두었으나,
    보고서 표에 경로가 그대로 실리면 안 된다. 추론 강도를 올리면 자료의
    표를 열까지 그대로 옮겨 적으므로 여기서 결정론적으로 지운다.
    """
    out, i = [], 0
    while i < len(lines):
        if not lines[i].lstrip().startswith("|"):
            out.append(lines[i]); i += 1; continue
        j = i
        while j < len(lines) and lines[j].lstrip().startswith("|"):
            j += 1
        block = lines[i:j]
        rows = [_cells(b) for b in block]
        width = max(len(r) for r in rows)
        body = [r for n, r in enumerate(rows) if n >= 2]   # 머리글·구분선 제외
        drop = set()
        for col in range(width):
            vals = [r[col].strip() for r in body if col < len(r) and r[col].strip()]
            if vals and all(_is_path(v) for v in vals):
                drop.add(col)
        if drop:
            for r in rows:
                keep = [c for n, c in enumerate(r) if n not in drop]
                out.append("| " + " | ".join(x.strip() for x in keep) + " |")
        else:
            out.extend(block)
        i = j
    return out


def default_min_figures():
    """그림 목표. make_brief.py 가 남긴 값이 있으면 그것을 쓴다.

    다른 물질로 돌리면 쓸 수 있는 그림 수가 달라진다. 11장으로 고정해 두면
    있지도 않은 그림을 요구하게 되므로, 자료를 만들 때 센 값을 따른다.
    """
    for cand in (os.path.join("report", "figure_target.txt"),
                 "figure_target.txt"):
        try:
            with open(cand, encoding="utf-8") as fh:
                v = int(fh.read().strip())
            if 0 < v <= 40:
                return v
        except (OSError, ValueError):
            continue
    return 11

def clean_lines(lines):
    """보이지 않는 문자를 지우고, 손으로 쓴 캡션 문단을 걷어낸다."""
    lines = drop_guidance(drop_path_columns([strip_internal(ln) for ln in lines]))
    out, dropped = [], 0
    for i, line in enumerate(lines):
        line = line.translate(INVISIBLE)
        if MANUAL_CAPTION.match(line) and line.strip():
            # 바로 앞뒤 두 줄 안에 그림이 있으면 중복 캡션으로 본다.
            near = lines[max(0, i - 2):i + 3]
            if any(l.strip().startswith("![") for l in near):
                dropped += 1
                continue
        out.append(line)
    if dropped:
        print("  (그림 캡션이 중복된 문단 %d개를 자동으로 제거했습니다)" % dropped)
    return out


def set_body_pt(pt):
    """본문 글꼴 크기를 바꾼다. 자동 맞춤에서 호출한다."""
    global BODY_PT, BODY_SIZE
    BODY_PT = pt
    BODY_SIZE = Pt(pt)
    # 기본값으로 BODY_SIZE 를 쓰는 함수들의 기본 인자도 함께 갱신한다.
    _set_font.__defaults__ = (BODY_FONT, BODY_SIZE, False, None)
    _add_inline.__defaults__ = (BODY_SIZE, False)


def estimate_pages_at(lines, figures, pt):
    """글꼴 크기 pt 에서의 예상 쪽수. 본문과 표는 크기에 비례해 줄고,
    그림은 크기와 무관하므로 그대로 둔다."""
    _estimate_pages(lines, figures, 0)
    d = getattr(_estimate_pages, "last", {})
    scale = pt / 10.5
    return max(1, round(d.get("text_chars", 0) / 1700 * scale
                        + d.get("table_rows", 0) * 0.066 * scale
                        + figures * 0.34 + 0.2))


def fit_body_pt(lines, figures, max_pages):
    """상한에 들어가는 가장 큰 글꼴 크기를 고른다. 없으면 가장 작은 것.

    글꼴을 줄이면 줄바꿈이 다시 일어나 추정이 실제보다 낙관적으로 나온다.
    실측에서 10.0pt 추정 20쪽이 실제 21쪽이었다. 그래서 축소할 때는
    여유분 0.6쪽을 더해 보수적으로 고른다.
    """
    for pt in FIT_STEPS:
        est = estimate_pages_at(lines, figures, pt)
        if pt < FIT_STEPS[0]:
            est = max(1, round(est + 0.6))
        if est <= max_pages:
            return pt, True
    return FIT_STEPS[-1], False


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

    # 실측 보정(2026-12-16). 네 판본의 실제 쪽수와 대조해 계수를 맞췄다.
    #   본문 17,784자+표138행+그림8장 → 실제 22쪽
    #   본문 18,847자+표 71행+그림10장 → 실제 20쪽
    #   본문 15,978자+표 90행+그림11장 → 실제 19쪽
    #   본문 14,989자+표100행+그림11장 → 실제 19쪽
    # 표 행 계수를 0.078 로 두면 100행에서 1.2쪽을 과대평가한다.
    pages = text_chars / 1700 + figures * 0.34 + table_rows * 0.066 + 0.2
    _estimate_pages.last = {"text_chars": text_chars, "table_rows": table_rows}
    return max(1, round(pages))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--md", required=True, help="보고서 마크다운 원고 경로")
    ap.add_argument("--out", required=True, help="출력 .docx 경로")
    ap.add_argument("--figures-root", action="append", default=[],
                    help="그림을 찾을 기준 폴더 (여러 번 지정 가능)")
    ap.add_argument("--max-pages", type=int, default=25)
    ap.add_argument("--check-only", action="store_true",
                    help="docx 를 만들지 않고 분량만 점검한다. 변환 전에 쓰면 빠르다.")
    ap.add_argument("--min-figures", type=int, default=default_min_figures(),
                    help="이 수보다 그림이 적으면 경고한다(가독성 배점).")
    args = ap.parse_args()

    roots = args.figures_root or ["results", "../../results"]
    roots = [os.path.abspath(r) for r in roots if os.path.isdir(r)]

    if args.check_only:
        import re as _re
        lines = clean_lines(open(args.md, encoding="utf-8").read().split("\n"))
        figs = sum(1 for l in lines if l.strip().startswith("!["))
        # 점검은 항상 기본 글꼴 기준으로 한다. 글꼴 축소는 변환 단계의
        # 안전망이지 분량을 맞추는 수단이 아니다.
        pages = estimate_pages_at(lines, figs, FIT_STEPS[0])
        pt_fallback, fits_any = fit_body_pt(lines, figs, args.max_pages)
        d = getattr(_estimate_pages, "last", {})
        tc, rows = d.get("text_chars", 0), d.get("table_rows", 0)
        B_TEXT, B_ROWS, B_FIGS = 13000, 120, default_min_figures()
        print("분량 점검 (docx 는 만들지 않음)")
        print("  본문 %s자 / 예산 %s자  %s" % (
            format(tc, ","), format(B_TEXT, ","),
            "← %s자 초과" % format(tc - B_TEXT, ",") if tc > B_TEXT else "OK"))
        print("  표 %d행 / 예산 %d행  %s" % (
            rows, B_ROWS, "← %d행 초과" % (rows - B_ROWS) if rows > B_ROWS else "OK"))
        print("  그림 %d장 / 목표 %d장  %s" % (
            figs, B_FIGS, "← %d장 부족" % (B_FIGS - figs) if figs < B_FIGS else "OK"))
        print()
        print()
        print_section_report(args.md)
        pages_ok = pages <= args.max_pages
        figs_ok = figs >= B_FIGS
        print("  예상 분량 %d쪽 (상한 %d쪽, 기본 본문 %.1fpt) — %s"
              % (pages, args.max_pages, FIT_STEPS[0], "OK" if pages_ok else "초과"))
        if not pages_ok:
            print()
            print("  안전망: 본문을 줄이기 어려우면 그대로 변환해도 된다.")
            print("  변환기가 글꼴을 %.1fpt 까지 자동으로 줄여 %d쪽에 맞춘다."
                  % (pt_fallback, args.max_pages))
            print("  **다만 글꼴 축소는 최후 수단이다.** 읽기 불편해지므로")
            print("  먼저 본문을 줄여 볼 것. 두 번 줄여 봐도 상한을 못 맞추면")
            print("  더 붙들지 말고 변환으로 넘어간다. 분량 때문에 보고서가")
            print("  만들어지지 않는 일은 없어야 한다.")
        print()
        if pages_ok and figs_ok:
            print("  판정: OK, 변환해도 좋다")
        elif pages_ok and not figs_ok:
            print("  판정: 아직 끝나지 않았다 — 쪽수는 맞지만 **그림이 %d장 부족**하다."
                  % (B_FIGS - figs))
            print("  그림은 가독성 배점이 걸린 항목이므로 모자란 채로 마치지 마라.")
            print("  표 %d행을 줄이면 그림 한 장이 들어간다. 표가 예산(%d행)을"
                  % (round(0.34 / 0.066), B_ROWS))
            print("  넘었다면 거기서 덜어 그림 자리를 만든다.")
            print("  BRIEF.md 의 그림 자료 절에서 쓸 그림을 고른다. 3절에는")
            print("  문헌 경로의 1·2·3단계를 연속으로 넣는다.")
        else:
            print("  판정: 초과. 줄인 뒤 다시 점검할 것")
        raise SystemExit(0 if (pages_ok and figs_ok) else 1)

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
        print("    표 %d행      → 약 %.1f쪽" % (rows, rows * 0.066))
        print("    그림 %d장    → 약 %.1f쪽" % (
            stats["figure_count"], stats["figure_count"] * 0.34))
        print()
        # 예산과 대조해 어느 쪽이 넘쳤는지 짚어 준다. 표만 깎아도
        # 줄지 않는 경우가 있으므로, 초과한 항목을 지목해야 한다.
        B_TEXT, B_ROWS, B_FIGS = 13000, 120, default_min_figures()
        tc = stats.get("text_chars", 0)
        over_text = tc - B_TEXT
        over_rows = rows - B_ROWS
        print("  예산 대조")
        print("    본문 %s자 (예산 %s자) %s" % (
            format(tc, ","), format(B_TEXT, ","),
            "← %s자 초과" % format(over_text, ",") if over_text > 0 else "OK"))
        print("    표 %d행 (예산 %d행) %s" % (
            rows, B_ROWS, "← %d행 초과" % over_rows if over_rows > 0 else "OK"))
        print("    그림 %d장 (목표 %d장)" % (stats["figure_count"], B_FIGS))
        print()
        if over_text > 0 and over_rows <= 0:
            print("  [진단] 표는 이미 예산 안이다. **본문이 길어서 넘친다.**")
            print("  표를 더 깎아도 줄지 않는다. 본문을 %s자 줄여야 한다."
                  % format(over_text, ","))
            print("  줄이는 법: 같은 내용을 표와 본문에 두 번 쓴 곳을 찾아 본문 쪽을")
            print("  지운다. 수치를 하나씩 읽어 주는 문장, 앞 절에서 한 말을 다시")
            print("  꺼내는 문단, '~라는 뜻이다' 로 풀어 쓴 중복 설명을 먼저 지운다.")
            print("  절을 통째로 빼지는 말 것. 열한 절은 모두 있어야 한다.")
        elif over_rows > 0:
            print("  [진단] 표가 예산을 넘는다. 표에서 %d행을 줄이면 약 %.1f쪽이 준다."
                  % (over_rows, over_rows * 0.066))
            if over_text > 0:
                print("  본문도 %s자 초과다. 둘 다 줄여야 한다." % format(over_text, ","))
        else:
            print("  [진단] 본문과 표 모두 예산 안인데 분량이 넘는다.")
            print("  그림이 목표보다 많지 않은지 확인하고, 본문을 조금 더 줄인다.")
        print()
        print_section_report(args.md)
        print("  남은 초과분 %d쪽 = 본문 %s자 또는 표 %d행에 해당한다."
              % (over, format(round(over * 1700), ","), round(over / 0.066)))
        print("  그림은 줄이지 않는다. 다만 20쪽 상한이 그림 수보다 우선한다.")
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
    print(f"  제목 {stats['headings']}개 · 그림 {stats['figure_count']}개 · 표 {stats['tables']}개 · 본문 {stats.get('body_pt', 10.5)}pt")
    print(f"  예상 분량: 약 {stats['estimated_pages']}쪽 (상한 {stats['max_pages']}쪽)")
    if stats["figure_count"] < args.min_figures:
        print()
        print("=" * 64)
        print("  그림이 부족합니다 — %d장 (목표 %d장)"
              % (stats["figure_count"], args.min_figures))
        print("=" * 64)
        print("  가독성 배점 30점이 걸려 있고, 공지는 구조 정보를 이미지로")
        print("  첨부하라고 요구합니다. 그림 %d장을 더 넣으십시오."
              % (args.min_figures - stats["figure_count"]))
        print()
        print("  배치: 대상 물질 구조 3장 + 단계별 반응식 6장 + 3차원 캡처 2장")
        print("  고를 수 있는 그림 목록은 report/BRIEF.md 의 그림 자료 절에 있습니다.")
        print()
        print("  [우선순위] 20쪽 상한은 제출 규정이므로 절대 넘기지 마십시오.")
        print("  그림 수는 그 안에서 맞추는 목표입니다. 그림을 더 넣으려면 먼저")
        print("  표 행이나 본문을 줄여 자리를 만드십시오(표 5행 = 그림 1장).")
        print("  자리를 못 만들면 그림 수가 모자란 채로 두는 편이 낫습니다.")
        print()

    if stats["figures_missing"]:
        print("  [경고] 찾지 못한 그림:")
        for f in stats["figures_missing"]:
            print(f"    - {f}")

        sys.exit(2)


if __name__ == "__main__":
    main()
