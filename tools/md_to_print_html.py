#!/usr/bin/env python3
"""Generate printer-friendly HTML for every card in index.yaml.

Requires PyYAML. Run from the repository root:
    python3 tools/md_to_print_html.py

Output: output/<card-stem>.html plus output/index.html
"""

from __future__ import annotations

import html
import re
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parent.parent
INDEX_FILE = ROOT / "index.yaml"
OUT_DIR = ROOT / "output"


# ---------------------------------------------------------------------------
# Markdown subset used by the cards
# ---------------------------------------------------------------------------

def split_front_matter(text: str) -> tuple[dict[str, Any], str]:
    if text.startswith("---\n"):
        end = text.find("\n---", 4)
        if end != -1:
            fm = yaml.safe_load(text[4:end]) or {}
            body = text[end + 4 :].lstrip("\n")
            return fm, body
    return {}, text


def inline(text: str) -> str:
    """Inline markdown: code spans, bold, links. Code is protected first."""
    code_spans: list[str] = []

    def stash_code(match: re.Match[str]) -> str:
        code_spans.append(match.group(1))
        return f"\x00{len(code_spans) - 1}\x00"

    text = re.sub(r"`([^`]+)`", stash_code, text)
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', text)

    for i, code in enumerate(code_spans):
        text = text.replace(
            f"\x00{i}\x00", f"<code>{html.escape(code, quote=False)}</code>"
        )
    return text


def is_table_separator(line: str) -> bool:
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    return bool(cells) and all(re.fullmatch(r":?-{3,}:?", c) for c in cells)


def render_table(lines: list[str]) -> str:
    rows = []
    for line in lines:
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        rows.append(cells)

    header = rows[0]
    body = rows[2:] if len(rows) > 2 else []
    cls = ' class="keep"' if len(rows) <= 8 else ""
    out = [f"<table{cls}>", "<thead><tr>"]
    out.extend(f"<th>{inline(cell)}</th>" for cell in header)
    out.append("</tr></thead>")
    if body:
        out.append("<tbody>")
        for row in body:
            out.append("<tr>")
            out.extend(f"<td>{inline(cell)}</td>" for cell in row)
            out.append("</tr>")
        out.append("</tbody>")
    out.append("</table>")
    return "\n".join(out)


def markdown_to_html(text: str) -> str:
    lines = text.splitlines()
    out: list[str] = []
    para: list[str] = []
    list_items: list[str] = []
    list_kind: str | None = None
    i = 0

    def flush_para() -> None:
        nonlocal para
        if para:
            out.append(f"<p>{inline(' '.join(para))}</p>")
            para = []

    def flush_list() -> None:
        nonlocal list_items, list_kind
        if list_kind and list_items:
            tag = "ul" if list_kind == "ul" else "ol"
            cls = ' class="checklist"' if any('class="check"' in x for x in list_items) else ""
            out.append(f"<{tag}{cls}>")
            out.extend(list_items)
            out.append(f"</{tag}>")
        list_items = []
        list_kind = None

    while i < len(lines):
        line = lines[i]

        if not line.strip():
            flush_para()
            flush_list()
            i += 1
            continue

        fence = re.match(r"^```(\w*)\s*$", line)
        if fence:
            flush_para()
            flush_list()
            lang = fence.group(1)
            code_lines = []
            i += 1
            while i < len(lines) and not re.match(r"^```\s*$", lines[i]):
                code_lines.append(lines[i])
                i += 1
            i += 1  # closing fence
            code = html.escape("\n".join(code_lines), quote=False)
            attr = f' data-lang="{html.escape(lang, quote=True)}"' if lang else ""
            out.append(f"<pre{attr}><code>{code}</code></pre>")
            continue

        heading = re.match(r"^(#{1,6})\s+(.*)$", line)
        if heading:
            flush_para()
            flush_list()
            level = len(heading.group(1))
            out.append(f"<h{level}>{inline(heading.group(2))}</h{level}>")
            i += 1
            continue

        if line.startswith("|") and i + 1 < len(lines) and is_table_separator(lines[i + 1]):
            flush_para()
            flush_list()
            table_lines = [line, lines[i + 1]]
            i += 2
            while i < len(lines) and lines[i].startswith("|"):
                table_lines.append(lines[i])
                i += 1
            # Keep the separator row; render_table skips it.
            out.append(render_table(table_lines))
            continue

        bullet = re.match(r"^[-*]\s+(.*)$", line)
        if bullet:
            flush_para()
            if list_kind not in (None, "ul"):
                flush_list()
            list_kind = "ul"
            body = bullet.group(1)
            check = re.match(r"^\[([ xX])\]\s+(.*)$", body)
            if check:
                checked = " checked" if check.group(1).lower() == "x" else ""
                list_items.append(
                    f'<li class="check"><span class="box{checked}" aria-hidden="true"></span><span class="check-text">{inline(check.group(2))}</span></li>'
                )
            else:
                list_items.append(f"<li>{inline(body)}</li>")
            i += 1
            continue

        ordered = re.match(r"^\d+\.\s+(.*)$", line)
        if ordered:
            flush_para()
            if list_kind not in (None, "ol"):
                flush_list()
            list_kind = "ol"
            list_items.append(f"<li>{inline(ordered.group(1))}</li>")
            i += 1
            continue

        if line.startswith(">"):
            flush_para()
            flush_list()
            quote_lines = []
            while i < len(lines) and lines[i].startswith(">"):
                quote_lines.append(lines[i].lstrip(">").strip())
                i += 1
            out.append(f"<blockquote><p>{inline(' '.join(quote_lines))}</p></blockquote>")
            continue

        if re.match(r"^---+$", line.strip()):
            flush_para()
            flush_list()
            out.append("<hr>")
            i += 1
            continue

        para.append(line.strip())
        i += 1

    flush_para()
    flush_list()
    return "\n".join(out)


# ---------------------------------------------------------------------------
# Page shell
# ---------------------------------------------------------------------------

def page(title: str, body: str, toolbar: bool = True) -> str:
    toolbar_html = ""
    if toolbar:
        toolbar_html = """
<div class="toolbar no-print">
  <a href="index.html">All cards</a>
  <button type="button" onclick="window.print()">Print this card</button>
</div>"""

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
  @page {{
    size: A4;
    margin: 17mm 16mm 18mm 16mm;
  }}

  :root {{
    --ink: #111;
    --muted: #555;
    --rule: #bbb;
    --code-bg: #f5f5f5;
  }}

  * {{ box-sizing: border-box; }}

  html {{ font-size: 10.5pt; }}

  body {{
    margin: 0;
    padding: 0;
    color: var(--ink);
    background: #e9e9e9;
    font-family: "DejaVu Serif", Georgia, "Times New Roman", serif;
    line-height: 1.42;
    orphans: 3;
    widows: 3;
  }}

  .page {{
    width: 210mm;
    min-height: 297mm;
    margin: 0 auto;
    padding: 18mm 16mm;
    background: #fff;
    box-shadow: 0 1mm 4mm rgba(0, 0, 0, .18);
  }}

  .toolbar {{
    position: sticky;
    top: 0;
    z-index: 10;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 4mm;
    padding: 2.5mm 4mm;
    background: #222;
    color: #fff;
    font-family: "DejaVu Sans", sans-serif;
    font-size: 9pt;
  }}

  .toolbar a {{
    color: #fff;
    text-decoration: none;
    border-bottom: .4pt solid rgba(255,255,255,.5);
  }}

  .toolbar button {{
    font: inherit;
    padding: 1.2mm 3mm;
    border: .5pt solid #fff;
    border-radius: 1mm;
    background: transparent;
    color: #fff;
    cursor: pointer;
  }}

  .eyebrow {{
    margin: 0 0 1.5mm;
    font-family: "DejaVu Sans", sans-serif;
    font-size: 8pt;
    letter-spacing: .12em;
    text-transform: uppercase;
    color: var(--muted);
  }}

  h1, h2, h3, h4, h5, h6 {{
    font-family: "DejaVu Sans", Arial, sans-serif;
    line-height: 1.18;
    break-after: avoid;
    page-break-after: avoid;
  }}

  h1 {{
    margin: 0 0 3mm;
    padding-bottom: 3mm;
    border-bottom: 1.4pt solid var(--ink);
    font-size: 20pt;
  }}

  h2 {{
    margin: 8mm 0 3mm;
    padding-bottom: 1.5mm;
    border-bottom: .6pt solid var(--rule);
    font-size: 14pt;
  }}

  h3 {{
    margin: 6mm 0 2mm;
    font-size: 11.5pt;
  }}

  h4 {{
    margin: 5mm 0 2mm;
    font-size: 10.5pt;
  }}

  p {{ margin: 0 0 2.4mm; }}

  a {{
    color: var(--ink);
    text-decoration: underline;
    text-underline-offset: .4mm;
  }}

  code {{
    padding: 0 .5mm;
    border: .3pt solid #ddd;
    border-radius: .8mm;
    background: #f2f2f2;
    font-family: "DejaVu Sans Mono", "Courier New", monospace;
    font-size: 8.8pt;
  }}

  pre {{
    margin: 2.5mm 0 3.5mm;
    padding: 2.2mm 2.5mm;
    border: .5pt solid var(--rule);
    border-left: 2pt solid #555;
    background: var(--code-bg);
    font-family: "DejaVu Sans Mono", "Courier New", monospace;
    font-size: 8.2pt;
    line-height: 1.35;
    white-space: pre-wrap;
    overflow-wrap: break-word;
    break-inside: auto;
    page-break-inside: auto;
    box-decoration-break: clone;
    -webkit-box-decoration-break: clone;
  }}

  pre code {{
    padding: 0;
    border: 0;
    background: none;
    font-size: inherit;
    white-space: inherit;
    overflow-wrap: inherit;
  }}

  pre[data-lang]::before {{
    content: attr(data-lang);
    display: block;
    margin-bottom: 1.2mm;
    color: var(--muted);
    font-family: "DejaVu Sans", sans-serif;
    font-size: 6.8pt;
    letter-spacing: .1em;
    text-transform: uppercase;
  }}

  table {{
    width: 100%;
    margin: 3mm 0 4mm;
    border-collapse: collapse;
    font-family: "DejaVu Sans", Arial, sans-serif;
    font-size: 9pt;
    break-inside: auto;
    page-break-inside: auto;
  }}

  thead {{ display: table-header-group; }}

  table.keep {{
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  tr {{
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  th, td {{
    padding: 1.4mm 1.8mm;
    border: .5pt solid #777;
    text-align: left;
    vertical-align: top;
  }}

  th {{
    background: #ececec;
    font-weight: 700;
  }}

  ul, ol {{
    margin: 0 0 3mm 5mm;
    padding: 0;
  }}

  li {{
    margin: 0 0 1.2mm;
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  ul.checklist {{ list-style: none; margin-left: 0; padding-left: 0; }}

  li.check {{
    position: relative;
    list-style: none;
    margin: 0 0 1.6mm;
    padding-left: 6mm;
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  li.check .box {{
    position: absolute;
    left: 0;
    top: .55mm;
    width: 3.2mm;
    height: 3.2mm;
    border: .7pt solid #333;
    background: #fff;
  }}

  li.check .check-text {{ display: inline; }}

  li.check .box.checked::after {{
    content: "✓";
    display: block;
    margin-top: -1.1mm;
    font-family: "DejaVu Sans", sans-serif;
    font-size: 9pt;
    line-height: 1;
    text-align: center;
  }}

  blockquote {{
    margin: 3mm 0;
    padding: 1.5mm 0 1.5mm 4mm;
    border-left: 2pt solid #999;
    color: #333;
  }}

  blockquote p {{ margin: 0; }}

  hr {{
    margin: 6mm 0;
    border: 0;
    border-top: .6pt solid var(--rule);
  }}

  .card-header {{ margin-bottom: 7mm; }}

  .meta {{
    display: flex;
    flex-wrap: wrap;
    gap: 1.5mm 5mm;
    padding: 2mm 0;
    border-top: .6pt solid var(--rule);
    border-bottom: .6pt solid var(--rule);
    font-family: "DejaVu Sans", sans-serif;
    font-size: 8.4pt;
    color: #333;
  }}

  .meta b {{
    color: var(--muted);
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: .06em;
    font-size: 7.2pt;
  }}

  .badge {{
    display: inline-block;
    padding: .5mm 1.5mm;
    border: .5pt solid #333;
    border-radius: 1mm;
    font-family: "DejaVu Sans", sans-serif;
    font-size: 7.2pt;
    letter-spacing: .06em;
    text-transform: uppercase;
  }}

  .card-footer {{
    margin-top: 10mm;
    padding-top: 2mm;
    border-top: .6pt solid var(--rule);
    font-family: "DejaVu Sans", sans-serif;
    font-size: 7.6pt;
    color: var(--muted);
    display: flex;
    justify-content: space-between;
    gap: 4mm;
  }}

  .index-list {{
    margin-top: 5mm;
    font-family: "DejaVu Sans", sans-serif;
  }}

  .index-list td:first-child {{ font-weight: 700; }}

  .physical-meta {{
    display: block;
    color: #666;
    font-size: 7.2pt;
    font-weight: 400;
  }}

  @media screen {{
    body {{ padding: 8mm 0; }}
  }}

  @media print {{
    body {{
      background: #fff;
      font-size: 10.5pt;
    }}

    .page {{
      width: auto;
      min-height: 0;
      margin: 0;
      padding: 0;
      box-shadow: none;
    }}

    .no-print {{ display: none !important; }}

    a {{
      color: #000;
      text-decoration: none;
    }}

    blockquote {{
      break-inside: avoid;
      page-break-inside: avoid;
    }}

    table {{
      break-inside: auto;
      page-break-inside: auto;
    }}

    pre {{
      break-inside: auto;
      page-break-inside: auto;
    }}
  }}
</style>
</head>
<body>
{toolbar_html}
<main class="page">
{body}
</main>
</body>
</html>
"""


def render_card(stem: str, fm: dict[str, Any], topic: str, body: str) -> str:
    # The body starts with the card's own H1; the topic from index.yaml is
    # the print title, so drop that first H1 to avoid duplication.
    body = re.sub(r"\A#\s+.*\n+", "", body, count=1).strip()
    rendered = markdown_to_html(body)

    axis = str(fm.get("axis", "")).strip()
    difficulty = str(fm.get("difficulty", "")).strip()
    status = str(fm.get("status", "draft")).strip()
    reviewed = str(fm.get("last_reviewed", "")).strip()
    syntax = str(fm.get("syntax", "")).strip()

    meta_bits = [
        f"<span><b>Axis</b> {html.escape(axis)}</span>",
        f"<span><b>Difficulty</b> {html.escape(difficulty.title())}</span>",
        f'<span><b>Status</b> <span class="badge">{html.escape(status)}</span></span>',
    ]
    if reviewed:
        meta_bits.append(f"<span><b>Reviewed</b> {html.escape(reviewed)}</span>")
    if syntax:
        meta_bits.append(f"<span><b>Syntax</b> <code>{html.escape(syntax)}</code></span>")

    header = f"""
<header class="card-header">
  <div class="eyebrow">C++ Flash Card · Axis {html.escape(axis)} · {html.escape(difficulty.title())}</div>
  <h1>{html.escape(topic)}</h1>
  <div class="meta">{''.join(meta_bits)}</div>
</header>
"""

    footer = f"""
<footer class="card-footer">
  <span>Source: {html.escape(stem)}.md</span>
  <span>Axis {html.escape(axis)} · {html.escape(difficulty.title())} · {html.escape(status)}</span>
</footer>
"""

    return page(topic, header + rendered + footer)


def render_index(entries: list[dict[str, Any]]) -> str:
    rows = []
    for entry in entries:
        physical_html = entry.get("physical_html") or ""
        if physical_html:
            physical_id = entry.get("physical_id") or "Physical"
            physical_date = entry.get("physical_date") or ""
            date_html = (
                f'<span class="physical-meta">{html.escape(physical_date)}</span>'
                if physical_date
                else ""
            )
            physical_cell = (
                f'<a href="{html.escape(physical_html)}">{html.escape(physical_id)}</a>'
                f"{date_html}"
            )
        else:
            physical_cell = "—"
        rows.append(
            "<tr>"
            f"<td>{html.escape(entry['topic'])}</td>"
            f"<td>{html.escape(str(entry['axis']))}</td>"
            f"<td>{html.escape(str(entry['difficulty']).title())}</td>"
            f"<td>{html.escape(str(entry['status']))}</td>"
            f'<td><a href="{html.escape(entry["stem"])}.html">Card</a></td>'
            f"<td>{physical_cell}</td>"
            f'<td><a href="../{html.escape(entry["file"])}">Markdown</a></td>'
            "</tr>"
        )

    quiz_links = []
    if (OUT_DIR / "vector-true-false.html").exists():
        quiz_links.append('<a href="vector-true-false.html">True/false quiz</a>')
    if (OUT_DIR / "vector-multiple-choice.html").exists():
        quiz_links.append('<a href="vector-multiple-choice.html">Multiple-choice quiz</a>')
    quiz_link = (
        '<p class="no-print">Quizzes: ' + ' · '.join(quiz_links) + '</p>'
        if quiz_links
        else ''
    )
    pdf_files = sorted(OUT_DIR.glob("*.pdf"))
    pdf_link = (
        '<p class="no-print">PDFs: '
        + ' · '.join(f'<a href="{html.escape(pdf.name)}">{html.escape(pdf.name)}</a>' for pdf in pdf_files)
        + '</p>'
        if pdf_files
        else ''
    )

    body = f"""
<header class="card-header">
  <div class="eyebrow">C++ Flash Cards</div>
  <h1>Print index</h1>
  <div class="meta">
    <span><b>Cards</b> {len(entries)}</span>
    <span>Generated from index.yaml</span>
  </div>
</header>
<table class="index-list">
  <thead>
    <tr><th>Topic</th><th>Axis</th><th>Difficulty</th><th>Status</th><th>Card</th><th>Physical</th><th>Source</th></tr>
  </thead>
  <tbody>
    {''.join(rows)}
  </tbody>
</table>
<p class="no-print">Print individual cards from their HTML pages. The card pages hide this toolbar when printed.</p>
{quiz_link}
{pdf_link}
"""
    return page("C++ Flash Cards — Print", body, toolbar=False)


def main() -> None:
    index = yaml.safe_load(INDEX_FILE.read_text())
    cards = index.get("cards") or {}
    OUT_DIR.mkdir(exist_ok=True)

    entries = []
    for card_id, entry in cards.items():
        file_name = entry["file"]
        path = ROOT / file_name
        text = path.read_text()
        fm, body = split_front_matter(text)
        topic = entry.get("topic") or path.stem
        stem = path.stem
        physical = entry.get("physical") or {}
        physical_html = physical.get("html") or ""

        html_doc = render_card(stem, fm, topic, body)
        (OUT_DIR / f"{stem}.html").write_text(html_doc)

        entries.append(
            {
                "id": card_id,
                "stem": stem,
                "file": file_name,
                "topic": topic,
                "axis": fm.get("axis", ""),
                "difficulty": fm.get("difficulty", ""),
                "status": fm.get("status", ""),
                "physical_html": Path(physical_html).name if physical_html else "",
                "physical_id": physical.get("id", ""),
                "physical_date": str(physical.get("last_modified", "")),
            }
        )
        print(f"wrote output/{stem}.html")

    (OUT_DIR / "index.html").write_text(render_index(entries))
    print("wrote output/index.html")


if __name__ == "__main__":
    main()
