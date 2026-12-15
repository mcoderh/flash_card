#!/usr/bin/env python3
"""Generate 90x54 mm physical-card drafts for the non-vector-starter cards.

The HTML shell (fonts, print layout, footer positions, section-label styling)
is taken from output/A-starter-vector-001.card.html so every physical card
shares the same geometry.
"""

from __future__ import annotations

import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUTPUT = ROOT / "output"
TEMPLATE = OUTPUT / "A-starter-vector-001.card.html"
DATE = "2026-12-13"

CARDS = [
    {
        "stem": "B-intermediate-auto-001",
        "axis": "B",
        "color": "#2da44e",
        "title": "auto",
        "difficulty": "intermediate",
        "id": "P-002",
        "front": [
            ("Define", "prompt", ["deduction · refs dropped · top-level const · decltype?"]),
            (
                "Implement",
                "prompt",
                [
                    "int i · const ci · int& ri | auto a/b/c | "
                    "auto& · const auto& · auto&& | decltype(auto) g/h | static_assert"
                ],
            ),
            (
                "Traps",
                "api",
                [
                    "init-list · vector<bool> proxy · array decay",
                    "dangling decltype(auto) · temporary bind",
                ],
            ),
        ],
        "back": [
            (
                "Recite",
                "api",
                [
                    "auto^11^ · auto& · const auto& · auto&&",
                    "decltype(auto)^14^ · decltype((expr))",
                    "top-level const · low-level const",
                    "initializer_list · proxy · reference collapse",
                ],
            ),
            (
                "Misc",
                "api",
                [
                    "lambda · iterator · structured^17^",
                    "auto return^14^ · auto params^20^ · class members",
                ],
            ),
        ],
    },
    {
        "stem": "B-advanced-vector-002",
        "axis": "B",
        "color": "#2da44e",
        "title": "vector internals",
        "difficulty": "advanced",
        "id": "P-003",
        "front": [
            ("Define", "prompt", ["contiguous? capacity? growth? invalidation?"]),
            (
                "Implement",
                "prompt",
                [
                    "capacity probe | contiguity assert | reserve/data | "
                    "move steal | vector<bool>"
                ],
            ),
            (
                "Traps",
                "api",
                [
                    "growth factor · invalidation · reserve/resize",
                    "move-from · vector<bool> · throwing move",
                ],
            ),
        ],
        "back": [
            (
                "Recite",
                "api",
                [
                    "size · capacity · reserve · shrink_to_fit^11^",
                    "data · reallocation · invalidation",
                    "move_if_noexcept^11^ · noexcept · allocator",
                    "vector<bool> · proxy · sizeof/layout",
                ],
            ),
            ("Misc", "api", ["ASan · growth policy · allocator traits", "ABI · debug"]),
        ],
    },
    {
        "stem": "C-intermediate-container-001",
        "axis": "C",
        "color": "#8250df",
        "title": "sequence containers",
        "difficulty": "intermediate",
        "id": "P-004",
        "front": [
            ("Define", "prompt", ["ownership · size flexibility · access · interface"]),
            (
                "Implement",
                "prompt",
                [
                    "sum(span<const int>) | vector · array | "
                    "string_view | static_assert"
                ],
            ),
            (
                "Traps",
                "api",
                [
                    "fixed-size vector · by-value copy · dangling span",
                    "list default · vector key lookup · C array",
                ],
            ),
        ],
        "back": [
            (
                "Recite",
                "api",
                [
                    "vector · array^11^ · string · deque · list",
                    "span^20^ · string_view^17^ · map",
                    "owning vs non-owning",
                ],
            ),
            (
                "Misc",
                "api",
                [
                    "cache locality · O(1) ends · splice · stable refs",
                    "API boundary · const&/span",
                ],
            ),
        ],
    },
    {
        "stem": "A-starter-array-001",
        "axis": "A",
        "color": "#1f6feb",
        "title": "std::array",
        "difficulty": "starter",
        "id": "P-005",
        "front": [
            ("Define", "prompt", ["fixed N? inline? no allocation? N in type?"]),
            (
                "Implement",
                "prompt",
                [
                    "array<int, 3> a{1, 2, 3} | size/[]/at | fill | copy | static_assert"
                ],
            ),
            (
                "Traps",
                "api",
                [
                    "uninitialized · runtime N · bounds",
                    "push_back/resize · copy cost",
                ],
            ),
        ],
        "back": [
            (
                "Recite",
                "api",
                [
                    "array^11^ · N in type · inline storage",
                    "size/empty/max_size · [] · at · front/back/data",
                    "begin/end · fill · swap",
                    "copy/move · compare · get<I>",
                ],
            ),
            (
                "Misc",
                "api",
                [
                    "vector vs array · C array · span",
                    "structured^17^ · to_array^20^ · <=>^20^",
                ],
            ),
        ],
    },
    {
        "stem": "A-starter-allocator-002",
        "axis": "A",
        "color": "#1f6feb",
        "title": "std::allocator",
        "difficulty": "starter",
        "id": "P-006",
        "date": "2026-12-15",
        "front": [
            ("Define", "prompt", ["default? stateless? raw storage vs objects? traits?"]),
            (
                "Implement",
                "prompt",
                [
                    "allocator<int> · traits::allocate/construct | string[2] | "
                    "destroy/deallocate | vector default"
                ],
            ),
            (
                "Traps",
                "api",
                [
                    "deallocate != destroy · C++20 removals",
                    "allocate(0) · stateless · no pool state",
                ],
            ),
        ],
        "back": [
            (
                "Recite",
                "api",
                [
                    "value_type · size_type · difference_type",
                    "allocate(n) · allocate_at_least^23^ · deallocate(p, n)",
                    "traits: allocate · construct · destroy · rebind",
                    "removed^20^: pointer · rebind · construct · destroy · void · ==",
                    "is_always_equal · propagate_move · EBO",
                ],
            ),
            (
                "Misc",
                "api",
                [
                    "container default · pmr · custom",
                    "align · n match · exception rollback",
                ],
            ),
        ],
    },
    {
        "stem": "B-intermediate-iterator-001",
        "axis": "B",
        "color": "#2da44e",
        "title": "std::iterator",
        "difficulty": "intermediate",
        "id": "P-007",
        "date": "2026-12-15",
        "front": [
            ("Define", "prompt", ["old base? five typedefs? deprecated since^17^?"]),
            (
                "Implement",
                "prompt",
                [
                    "IntRange iterator | direct aliases · forward | "
                    "traits checks | std::find · range-for"
                ],
            ),
            (
                "Traps",
                "api",
                [
                    "deprecated warning^17^ · base != ops · bare iter traits",
                    "iterator_category vs iterator_concept^20^",
                ],
            ),
        ],
        "back": [
            (
                "Recite",
                "api",
                [
                    "iterator<Cat, T, Diff, Ptr, Ref>",
                    "iterator_category · value_type · difference_type",
                    "pointer · reference · iterator_concept^20^",
                    "traits specialization · legacy tags · concepts",
                ],
            ),
            (
                "Misc",
                "api",
                [
                    "direct aliases · default ctor · operations",
                    "iterator_traits stays · -Wdeprecated-declarations",
                ],
            ),
        ],
    },
]


def render_sections(sections: list[tuple[str, str, list[str]]]) -> str:
    out = []
    for label, kind, lines in sections:
        out.append(f'        <div class="section-label">{html.escape(label)}</div>')
        text = html.escape("\n".join(lines))
        text = re.sub(r"\^(\d+)\^", r"<sup>\1</sup>", text)
        if kind == "api":
            out.append(f'        <pre class="api">{text}</pre>')
        else:
            out.append(f'        <div class="prompt">{text.replace(chr(10), "<br>")}</div>')
    return "\n".join(out)


def render_card(spec: dict) -> str:
    card_date = spec.get("date", DATE)
    front = f"""    <section class="item">
      <div class="label">Front</div>
      <article class="card">
        <div class="axis">{spec["axis"]}</div>
        <h1>{html.escape(spec["title"])}</h1>

{render_sections(spec["front"])}
        <div class="file">{spec["id"]}</div>
        <div class="date">{card_date}</div>
      </article>
    </section>"""
    back = f"""    <section class="item">
      <div class="label">Back</div>
      <article class="card">
        <div class="axis">{spec["axis"]}</div>
{render_sections(spec["back"])}
        <div class="file">{spec["id"]}</div>
        <div class="date">{card_date}</div>
      </article>
    </section>"""
    return f"""<main class="sheet">
  <div class="row">

{front}

{back}

  </div>
</main>
</body>
</html>
"""


def make_html(spec: dict) -> str:
    head = TEMPLATE.read_text().split('<main class="sheet">', 1)[0]
    head = re.sub(
        r"<title>.*?</title>",
        f'<title>{html.escape(spec["axis"])} · {html.escape(spec["title"])} — physical card draft</title>',
        head,
        count=1,
    )
    head = head.replace("#1f6feb", spec["color"])
    return head + render_card(spec)


def make_markdown(spec: dict) -> str:
    def block(sections: list[tuple[str, str, list[str]]]) -> str:
        parts = []
        for label, _kind, lines in sections:
            parts.append(label)
            parts.extend(lines)
        return "\n".join(parts)

    return f"""# Physical card — {spec["axis"]} · `{spec["title"]}`

- **Size:** 90 × 54 mm (9 × 5.4 cm)
- **Axis:** {spec["axis"]} — {'Build' if spec['axis'] == 'A' else 'Diagnose' if spec['axis'] == 'B' else 'Judge'} (colored corner)
- **Difficulty:** {spec["difficulty"]}
- **Physical index:** {spec["id"]}
- **Last modified:** {spec.get("date", DATE)}

## Front

```text
{spec["title"]}

{block(spec["front"])}
```

## Back

```text
{block(spec["back"])}
```

## Print notes

- Printable draft: `{spec["stem"]}.card.html` (A4 sheet, two cards side by side).
- Print at **100% / actual size**, not “fit to page”.
- Cut on the dashed lines; each card body is exactly 90 × 54 mm.
- The global physical-card index belongs in the bottom-left corner, the last-modified date in the bottom-right corner, and the axis color in the top-right corner.
- Only prompts and keywords are allowed; keep answers and hints in the Markdown card.
"""


def main() -> None:
    for spec in CARDS:
        html_path = OUTPUT / f'{spec["stem"]}.card.html'
        md_path = OUTPUT / f'{spec["stem"]}.card.md'
        html_path.write_text(make_html(spec))
        md_path.write_text(make_markdown(spec))
        print(f"wrote output/{html_path.name}")
        print(f"wrote output/{md_path.name}")


if __name__ == "__main__":
    main()
