# Physical card — A · `std::array`

- **Size:** 90 × 54 mm (9 × 5.4 cm)
- **Axis:** A — Build (colored corner)
- **Difficulty:** starter
- **Physical index:** P-005
- **Last modified:** 2026-12-13

## Front

```text
std::array

Define
fixed N? inline? no allocation? N in type?
Implement
array<int, 3> a{1, 2, 3} | size/[]/at | fill | copy | static_assert
Traps
uninitialized · runtime N · bounds
push_back/resize · copy cost
```

## Back

```text
Recite
array^11^ · N in type · inline storage
size/empty/max_size · [] · at · front/back/data
begin/end · fill · swap
copy/move · compare · get<I>
Misc
vector vs array · C array · span
structured^17^ · to_array^20^ · <=>^20^
```

## Print notes

- Printable draft: `A-starter-array-001.card.html` (A4 sheet, two cards side by side).
- Print at **100% / actual size**, not “fit to page”.
- Cut on the dashed lines; each card body is exactly 90 × 54 mm.
- The global physical-card index belongs in the bottom-left corner, the last-modified date in the bottom-right corner, and the axis color in the top-right corner.
- Only prompts and keywords are allowed; keep answers and hints in the Markdown card.
