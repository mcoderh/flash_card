# Printable cards

From the repository root, start a local preview server:

```bash
./tools/preview.sh
```

It regenerates the HTML and serves `print/` on the first free port from `8000`. In VS Code Remote, forward the printed port and open `http://localhost:<port>/`.

To regenerate manually:

```bash
python3 tools/md_to_print_html.py
```

Open `index.html` to choose an A4 card or the 90 × 54 mm physical card. The `print/` folder combines both outputs: generated A4 card HTML and the physical-card draft files.

Suggested print settings:

- Paper: **A4**
- Scale: **100%** (do not use “fit to page”)
- Margins: default or none; the CSS sets its own page margins
- Background graphics: optional; the layout still works without them

The HTML is a reading/printing view. The Markdown files remain the source of truth.
