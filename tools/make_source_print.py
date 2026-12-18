#!/usr/bin/env python3
"""Create a print-ready HTML (and optional PDF) of a source file.

The output has a cover page, source line numbers, page numbers, and
line-wrapping for long lines. It is intended for paper review of headers
such as libstdc++'s stl_vector.h.

Examples:
    python3 tools/make_source_print.py \
        --input docs/source/stl_vector.h \
        --title "libstdc++ — bits/stl_vector.h" \
        --source-url "https://github.com/..." \
        --commit b624ebefa3a6a591924c0d680772ba89c5cd08d2 \
        --output output/stl_vector.print.html \
        --pdf output/stl_vector.print.pdf
"""

from __future__ import annotations

import argparse
import html
import re
from datetime import date
from pathlib import Path

try:
    from pygments.lexers import CppLexer
    from pygments.token import Token
except ImportError:  # pragma: no cover - Pygments is optional if unavailable
    CppLexer = None
    Token = None

ROOT = Path(__file__).resolve().parent.parent


def css_string(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ")


def token_css_class(ttype: object) -> str:
    """Map a Pygments token type to one of our print-friendly CSS classes."""
    if Token is None or ttype is None:
        return ""
    if ttype in Token.Comment.PreprocFile:
        return "tok-ppf"
    if ttype in Token.Comment.Preproc:
        return "tok-pre"
    if ttype in Token.Comment:
        return "tok-com"
    if ttype in Token.Keyword.Type:
        return "tok-kt"
    if ttype in Token.Keyword:
        return "tok-kw"
    if ttype in Token.Literal.String:
        return "tok-str"
    if ttype in Token.Literal.Number:
        return "tok-num"
    if ttype in Token.Name.Builtin:
        return "tok-bl"
    if ttype in Token.Name.Function:
        return "tok-fn"
    if ttype in Token.Name.Class:
        return "tok-cls"
    if ttype in Token.Name.Namespace:
        return "tok-ns"
    if ttype in Token.Name.Label:
        return "tok-lbl"
    return ""


def syntax_lines(source: str) -> list[list[tuple[object, str]]]:
    """Tokenize C++ source into per-line (token type, text) pieces.

    The concatenation of each line's pieces is guaranteed to equal the
    corresponding ``source.splitlines()`` line; if tokenization ever disagrees,
    fall back to plain text for that source so the printed copy never drifts.
    """
    expected = source.splitlines()
    if CppLexer is None:
        return [[(None, line)] for line in expected]

    lexer = CppLexer(stripnl=False, ensurenl=False)
    lines: list[list[tuple[object, str]]] = [[]]
    for ttype, text in lexer.get_tokens(source):
        if not text:
            continue
        parts = text.split("\n")
        for idx, part in enumerate(parts):
            if idx:
                lines.append([])
            if part:
                lines[-1].append((ttype, part))
    if source.endswith("\n") and lines and not lines[-1]:
        lines.pop()
    if not source:
        lines = []

    if len(lines) != len(expected) or any(
        "".join(text for _ttype, text in pieces) != line
        for pieces, line in zip(lines, expected)
    ):
        return [[(None, line)] for line in expected]
    return lines


def highlight_line(pieces: list[tuple[object, str]]) -> str:
    out: list[str] = []
    for ttype, text in pieces:
        escaped = html.escape(text, quote=False)
        css_class = token_css_class(ttype)
        if css_class:
            out.append(f'<span class="{css_class}">{escaped}</span>')
        else:
            out.append(escaped)
    return "".join(out)



def annotate_classes(source: str) -> tuple[str, int]:
    """Append ``// Name`` after class/struct/union closing braces.

    This is a lightweight source-annotation pass for reading copies. It masks
    comments and string literals, matches brace-delimited class definitions,
    and appends the annotation on the same line so source line numbers do not
    shift.
    """
    # Mask comments, string literals, and character literals while preserving
    # character positions and newlines.
    masked = list(source)
    i = 0
    state = "normal"
    while i < len(source):
        ch = source[i]
        nxt = source[i + 1] if i + 1 < len(source) else ""
        if state == "normal":
            if ch == "/" and nxt == "/":
                state = "line"
                masked[i] = masked[i + 1] = " "
                i += 2
                continue
            if ch == "/" and nxt == "*":
                state = "block"
                masked[i] = masked[i + 1] = " "
                i += 2
                continue
            if ch == '"':
                state = "string"
                masked[i] = " "
                i += 1
                continue
            if ch == "'":
                state = "char"
                masked[i] = " "
                i += 1
                continue
            i += 1
            continue
        if state == "line":
            if ch == "\n":
                state = "normal"
            else:
                masked[i] = " "
            i += 1
            continue
        if state == "block":
            if ch == "*" and nxt == "/":
                masked[i] = masked[i + 1] = " "
                state = "normal"
                i += 2
                continue
            if ch != "\n":
                masked[i] = " "
            i += 1
            continue
        if state in ("string", "char"):
            quote = '"' if state == "string" else "'"
            if ch == "\\":
                masked[i] = " "
                if i + 1 < len(source) and source[i + 1] != "\n":
                    masked[i + 1] = " "
                i += 2
                continue
            if ch == quote:
                state = "normal"
            if ch != "\n":
                masked[i] = " "
            i += 1
    code = "".join(masked)

    # Find class/struct/union definitions and the brace that opens them.
    pending: dict[int, str] = {}
    for match in re.finditer(r"\b(class|struct|union)\s+", code):
        keyword = match.group(1)
        before = code[max(0, match.start() - 8):match.start()]
        if keyword == "class" and re.search(r"\benum\s*$", before):
            continue
        # Skip attribute-like uppercase macros between the keyword and the
        # class name, e.g. ``struct _GLIBCXX17_DEPRECATED iterator``.
        j = match.end()
        name = ""
        while j < len(code):
            while j < len(code) and code[j].isspace():
                j += 1
            ident = re.match(r"[A-Za-z_]\w*", code[j:])
            if not ident:
                break
            candidate = ident.group(0)
            if re.fullmatch(r"_?[A-Z][A-Z0-9_]*", candidate):
                j += len(candidate)
                continue
            name = candidate
            break
        if not name:
            continue
        while j < len(code):
            if code[j] == "{":
                pending[j] = name
                break
            if code[j] == ";":
                break
            j += 1
        if not pending.get(j):
            # Template specializations may contain '>' and whitespace before
            # the opening brace; the scan above already handles them.
            pass

    # Walk braces and record class scopes.
    stack: list[tuple[str, int]] = []
    closes: list[tuple[int, str]] = []
    depth = 0
    for pos, ch in enumerate(code):
        if ch == "{":
            depth += 1
            name = pending.get(pos)
            if name:
                stack.append((name, depth))
        elif ch == "}":
            if stack and stack[-1][1] == depth:
                name, _ = stack.pop()
                closes.append((pos, name))
            depth -= 1

    if not closes:
        return source, 0

    # Convert character positions to line/column insertions, then apply from
    # the end of each line so multiple annotations on one line are stable.
    lines = source.splitlines(keepends=True)
    starts: list[int] = []
    offset = 0
    for line in lines:
        starts.append(offset)
        offset += len(line)

    inserts: dict[int, list[tuple[int, str]]] = {}
    for pos, name in closes:
        line_index = 0
        for idx, start in enumerate(starts):
            if start <= pos:
                line_index = idx
            else:
                break
        line = lines[line_index]
        rel = pos - starts[line_index]
        insert_at = rel + 1
        # Put the comment after the semicolon of ``};`` when present.
        k = insert_at
        while k < len(line) and line[k] in " \t":
            k += 1
        if k < len(line) and line[k] == ";":
            insert_at = k + 1
        inserts.setdefault(line_index, []).append((insert_at, name))

    for line_index, items in inserts.items():
        line = lines[line_index]
        for insert_at, name in sorted(items, key=lambda x: x[0], reverse=True):
            line = line[:insert_at] + f" // {name}" + line[insert_at:]
        lines[line_index] = line

    return "".join(lines), len(closes)

def render(
    source: str,
    *,
    title: str,
    source_url: str,
    commit: str,
    retrieved: str,
    input_name: str,
    font_size: float,
    line_height: float,
    margin_top: float,
    margin_x: float,
    margin_bottom: float,
    gutter: float,
    landscape: bool,
    columns: int,
    lines_per_column: int,
) -> str:
    page_size = "A4 landscape" if landscape else "A4"
    sheet_width = "297mm" if landscape else "210mm"
    sheet_height = "210mm" if landscape else "297mm"
    cover_height = "170mm" if landscape else "245mm"
    columns_css = ""

    lines = source.splitlines()
    token_lines = syntax_lines(source)
    total = len(lines)
    max_len = max((len(line) for line in lines), default=0)

    def line_div(number: int, pieces: list[tuple[object, str]]) -> str:
        return (
            f'<div class="line"><span class="ln">{number:>4}</span>'
            f'<span class="code">{highlight_line(pieces)}</span></div>'
        )

    if columns == 2:
        per_page = lines_per_column * 2
        pages = []
        for start in range(0, total, per_page):
            chunk = list(enumerate(token_lines[start:start + per_page], start=start + 1))
            left = chunk[:lines_per_column]
            right = chunk[lines_per_column:lines_per_column * 2]
            left_html = "\n".join(
                f'<span class="ln-inline">{n:>4}</span>  {highlight_line(pieces)}'
                for n, pieces in left
            )
            right_html = "\n".join(
                f'<span class="ln-inline">{n:>4}</span>  {highlight_line(pieces)}'
                for n, pieces in right
            )
            last = " last" if start + per_page >= total else ""
            pages.append(
                f'    <section class="code-page{last}">\n'
                f'      <table class="code-grid"><tr>\n'
                f'        <td><pre class="code-col">{left_html}</pre></td>\n'
                f'        <td><pre class="code-col">{right_html}</pre></td>\n'
                f'      </tr></table>\n'
                f'    </section>'
            )
        code_html = "\n".join(pages)
    else:
        line_html = "\n".join(
            line_div(i, pieces) for i, pieces in enumerate(token_lines, start=1)
        )
        code_html = f'    <section class="code-page last">\n      <div class="code">{line_html}</div>\n    </section>'

    commit_html = f'<span><b>Commit</b> {html.escape(commit)}</span>' if commit else ""
    source_html = (
        f'<p class="url"><b>Source:</b> <a href="{html.escape(source_url)}">{html.escape(source_url)}</a></p>'
        if source_url
        else ""
    )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<style>
  @page {{
    size: {page_size};
    margin: {margin_top}mm {margin_x}mm {margin_bottom}mm {margin_x}mm;
    @top-right {{
      content: "{css_string(title)}";
      font-family: "DejaVu Sans", sans-serif;
      font-size: 7pt;
      color: #666;
    }}
    @bottom-center {{
      content: "Page " counter(page) " of " counter(pages);
      font-family: "DejaVu Sans", sans-serif;
      font-size: 7.5pt;
      color: #555;
    }}
  }}

  @page:first {{
    @top-right {{ content: none; }}
    @bottom-center {{ content: none; }}
  }}

  * {{ box-sizing: border-box; }}

  html {{ font-size: 10pt; }}

  body {{
    margin: 0;
    color: #111;
    background: #e9e9e9;
    font-family: "DejaVu Sans", sans-serif;
    line-height: 1.4;
  }}

  .toolbar {{
    position: sticky;
    top: 0;
    z-index: 10;
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 12px;
    padding: 9px 14px;
    background: #222;
    color: #fff;
    font-size: 9pt;
  }}

  .toolbar button {{
    font: inherit;
    padding: 5px 12px;
    border: 1px solid #fff;
    border-radius: 4px;
    background: transparent;
    color: #fff;
    cursor: pointer;
  }}

  .sheet {{
    width: {sheet_width};
    min-height: {sheet_height};
    margin: 0 auto;
    padding: {margin_top}mm {margin_x}mm;
    background: #fff;
  }}

  .cover {{
    min-height: {cover_height};
    display: flex;
    flex-direction: column;
    justify-content: center;
    break-after: page;
    page-break-after: always;
  }}

  .eyebrow {{
    margin: 0 0 6mm;
    color: #666;
    font-size: 8pt;
    letter-spacing: .14em;
    text-transform: uppercase;
  }}

  .cover h1 {{
    margin: 0 0 6mm;
    font-size: 25pt;
    line-height: 1.1;
    letter-spacing: -0.02em;
  }}

  .meta {{
    display: flex;
    flex-wrap: wrap;
    gap: 3mm 8mm;
    padding: 4mm 0;
    border-top: 1.4pt solid #111;
    border-bottom: .6pt solid #bbb;
    font-size: 9pt;
    color: #333;
  }}

  .meta b {{
    color: #666;
    font-size: 7.5pt;
    letter-spacing: .08em;
    text-transform: uppercase;
  }}

  .url {{
    margin: 5mm 0 0;
    font-size: 8.5pt;
    color: #444;
    overflow-wrap: anywhere;
  }}

  .url a {{ color: #111; }}

  .note {{
    margin: 10mm 0 0;
    max-width: 150mm;
    color: #555;
    font-size: 9pt;
  }}

  .code-page {{
    break-before: page;
    page-break-before: always;
    break-after: page;
    page-break-after: always;
  }}

  .code-page.last {{
    break-after: auto;
    page-break-after: auto;
  }}

  .columns {{
    display: grid;
    grid-template-columns: 1fr 1fr;
    gap: 8mm;
    align-items: start;
  }}

  .code-column + .code-column {{
    padding-left: 4mm;
    border-left: .3pt solid #ddd;
  }}

  .code {{
    margin: 0;
    font-family: "DejaVu Sans Mono", "Courier New", monospace;
    font-size: {font_size}pt;
    line-height: {line_height};
    {columns_css}
  }}

  .code-grid {{
    width: 100%;
    table-layout: fixed;
    border-collapse: collapse;
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  .code-grid td {{
    width: 50%;
    vertical-align: top;
    padding: 0;
  }}

  .code-grid td + td {{
    padding-left: 4mm;
    border-left: .3pt solid #ddd;
  }}

  .code-col {{
    margin: 0;
    font-family: "DejaVu Sans Mono", "Courier New", monospace;
    font-size: {font_size}pt;
    line-height: {line_height};
    white-space: pre;
  }}

  .line {{
    position: relative;
    padding-left: {gutter}mm;
    break-inside: avoid;
    page-break-inside: avoid;
  }}

  .ln {{
    position: absolute;
    left: 0;
    width: {gutter}mm;
    padding-right: 1.5mm;
    color: #777;
    text-align: right;
    user-select: none;
    font-variant-numeric: tabular-nums;
  }}

  .ln-inline {{
    color: #777;
    user-select: none;
    font-variant-numeric: tabular-nums;
  }}

  .tok-com {{ color: #5c6b5c; }}
  .tok-pre {{ color: #7a3e9d; }}
  .tok-ppf {{ color: #8f4700; }}
  .tok-kw  {{ color: #0b4fa8; }}
  .tok-kt  {{ color: #006b66; }}
  .tok-str {{ color: #a31515; }}
  .tok-num {{ color: #9a3a00; }}
  .tok-fn  {{ color: #1f4e79; }}
  .tok-cls {{ color: #4b2e83; }}
  .tok-ns  {{ color: #4b2e83; }}
  .tok-bl  {{ color: #006b66; }}
  .tok-lbl {{ color: #8f4700; }}

  .line .code {{
    white-space: pre-wrap;
    overflow-wrap: anywhere;
    word-break: normal;
  }}

  @media print {{
    body {{ background: #fff; }}
    .toolbar {{ display: none; }}
    .sheet {{
      width: auto;
      min-height: 0;
      margin: 0;
      padding: 0;
    }}
    .cover {{ min-height: 0; }}
    a {{ color: #000; text-decoration: none; }}
  }}
</style>
</head>
<body>
  <div class="toolbar no-print">
    <span>{html.escape(title)}</span>
    <button type="button" onclick="window.print()">Print</button>
  </div>

  <main class="sheet">
    <section class="cover">
      <p class="eyebrow">Source reading copy</p>
      <h1>{html.escape(title)}</h1>
      <div class="meta">
        <span><b>File</b> {html.escape(input_name)}</span>
        <span><b>Lines</b> {total:,}</span>
        <span><b>Longest line</b> {max_len} chars</span>
        {commit_html}
        <span><b>Retrieved</b> {html.escape(retrieved)}</span>
      </div>
      {source_html}
      <p class="note">
        Margin numbers are source line numbers. Long lines are wrapped to fit the page.
        This is an unmodified source snapshot for paper review; see the file header for
        copyright and license terms.
      </p>
    </section>

{code_html}
  </main>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--title", default=None)
    parser.add_argument("--source-url", default="")
    parser.add_argument("--commit", default="")
    parser.add_argument("--retrieved", default=date.today().isoformat())
    parser.add_argument("--output", type=Path, default=None)
    parser.add_argument("--pdf", type=Path, default=None)
    parser.add_argument("--font-size", type=float, default=6.5)
    parser.add_argument("--line-height", type=float, default=1.1)
    parser.add_argument("--margin-top", type=float, default=13)
    parser.add_argument("--margin-x", type=float, default=12)
    parser.add_argument("--margin-bottom", type=float, default=15)
    parser.add_argument("--gutter", type=float, default=8)
    parser.add_argument("--landscape", action="store_true")
    parser.add_argument("--columns", type=int, choices=(1, 2), default=1)
    parser.add_argument("--lines-per-column", type=int, default=64)
    parser.add_argument("--annotate-classes", action="store_true", help="append // ClassName after class/struct/union closing braces")
    args = parser.parse_args()

    source = args.input.read_text(encoding="utf-8")
    annotated = 0
    if args.annotate_classes:
        source, annotated = annotate_classes(source)
        print(f"annotated {annotated} class/struct/union closing braces")
    title = args.title or args.input.name
    output = args.output or (ROOT / "output" / f"{args.input.stem}.print.html")

    doc = render(
        source,
        title=title,
        source_url=args.source_url,
        commit=args.commit,
        retrieved=args.retrieved,
        input_name=args.input.name,
        font_size=args.font_size,
        line_height=args.line_height,
        margin_top=args.margin_top,
        margin_x=args.margin_x,
        margin_bottom=args.margin_bottom,
        gutter=args.gutter,
        landscape=args.landscape,
        columns=args.columns,
        lines_per_column=args.lines_per_column,
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(doc, encoding="utf-8")
    print(f"wrote {output} ({len(source.splitlines()):,} lines)")

    if args.pdf:
        try:
            from weasyprint import HTML
        except ImportError as exc:
            raise SystemExit("PDF generation needs WeasyPrint: pip install weasyprint") from exc
        args.pdf.parent.mkdir(parents=True, exist_ok=True)
        HTML(string=doc, base_url=str(ROOT)).write_pdf(str(args.pdf))
        print(f"wrote {args.pdf}")


if __name__ == "__main__":
    main()
