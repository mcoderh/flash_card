# Printable cards

From the repository root, start a local preview server:

```bash
./tools/preview.sh
```

It regenerates the HTML and serves `output/` on the first free port from `8000`. In VS Code Remote, forward the printed port and open `http://localhost:<port>/`.

To regenerate manually:

```bash
python3 tools/md_to_print_html.py
```

Generate the interactive quiz pages:

```bash
python3 tools/make_true_false_html.py
python3 tools/make_multiple_choice_html.py
```

They read `exercises/vector/true_false.json` and `exercises/vector/multiple_choice.json`, and write `output/vector-true-false.html` and `output/vector-multiple-choice.html`.

Open `index.html` to choose an A4 card or the 90 × 54 mm physical card. The `output/` folder combines both outputs: generated A4 card HTML and the physical-card draft files.

Source snapshots in `docs/source/`:

- `stl_vector.h` — `bits/stl_vector.h`
- `array` — `<array>` (`include/std/array`)
- `stl_iterator_base_types.h` — `bits/stl_iterator_base_types.h`
- `allocator.h` — `bits/allocator.h`
- `new_allocator.h` — `bits/new_allocator.h`
- `c++allocator.h` — `bits/c++allocator.h` (from `config/allocator/new_allocator_base.h`)

The array, iterator, and allocator snapshots are from GCC 15.2.0 libstdc++ (`releases/gcc-15.2.0`, commit `5115c7e447fc07457443df874bf57840e8316d5f`), retrieved 2026-12-15.

Source reading copies:

- `stl_vector.print.html` / `.pdf` — portrait, single column, 23 pages
- `stl_vector.print.landscape.html` / `.pdf` — landscape, two columns, 7pt, 21 pages
- `vector.tcc.print.html` / `.pdf` — portrait, single column, 13 pages
- `vector.tcc.print.landscape.html` / `.pdf` — landscape, two columns, 7pt, 12 pages
- `array.print.html` / `.pdf` — portrait, single column, 6 pages
- `array.print.landscape.html` / `.pdf` — landscape, two columns, 7pt, 6 pages
- `stl_iterator_base_types.print.html` / `.pdf` — portrait, single column, 4 pages
- `stl_iterator_base_types.print.landscape.html` / `.pdf` — landscape, two columns, 6pt, 4 pages
- `allocator.print.html` / `.pdf` — portrait, single column, 4 pages
- `allocator.print.landscape.html` / `.pdf` — landscape, two columns, 6.5pt, 4 pages
- `new_allocator.print.html` / `.pdf` — portrait, single column, 3 pages
- `new_allocator.print.landscape.html` / `.pdf` — landscape, two columns, 7pt, 3 pages
- `cxx_allocator.print.html` / `.pdf` — portrait, single column, 2 pages
- `cxx_allocator.print.landscape.html` / `.pdf` — landscape, two columns, 7pt, 2 pages

The landscape copies of `stl_iterator_base_types` and `allocator` use smaller type (6pt and 6.5pt) so the annotated long lines still fit in two columns; the other landscape copies use 7pt.

Source print pages include print-friendly C++ syntax highlighting for comments, preprocessor directives, keywords, types, strings, numbers, and names using Pygments; if Pygments is unavailable, the generator falls back to plain text.

Generate the portrait version with:

```bash
python3 tools/make_source_print.py --input docs/source/stl_vector.h --title "libstdc++ — bits/stl_vector.h" --annotate-classes --output output/stl_vector.print.html --pdf output/stl_vector.print.pdf
```

Generate the compact landscape version with:

```bash
python3 tools/make_source_print.py --input docs/source/stl_vector.h --title "libstdc++ — bits/stl_vector.h" --annotate-classes --font-size 7 --line-height 1.1 --margin-top 12 --margin-x 12 --margin-bottom 12 --gutter 7 --landscape --columns 2 --lines-per-column 64 --output output/stl_vector.print.landscape.html --pdf output/stl_vector.print.landscape.pdf
```

Suggested print settings:

- Paper: **A4**
- Scale: **100%** (do not use “fit to page”)
- Margins: default or none; the CSS sets its own page margins
- Background graphics: optional; the layout still works without them

The HTML is a reading/printing view. The Markdown files remain the source of truth.
