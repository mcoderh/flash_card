# Physical card — B · `vector internals`

- **Size:** 90 × 54 mm (9 × 5.4 cm)
- **Axis:** B — Diagnose (colored corner)
- **Difficulty:** advanced
- **Physical index:** P-003
- **Last modified:** 2026-12-13

## Front

```text
vector internals

Define
contiguous? capacity? growth? invalidation?
Implement
capacity probe | contiguity assert | reserve/data | move steal | vector<bool>
Traps
growth factor · invalidation · reserve/resize
move-from · vector<bool> · throwing move
```

## Back

```text
Recite
size · capacity · reserve · shrink_to_fit^11^
data · reallocation · invalidation
move_if_noexcept^11^ · noexcept · allocator
vector<bool> · proxy · sizeof/layout
Misc
ASan · growth policy · allocator traits
ABI · debug
```

## Print notes

- Printable draft: `B-advanced-vector-002.card.html` (A4 sheet, two cards side by side).
- Print at **100% / actual size**, not “fit to page”.
- Cut on the dashed lines; each card body is exactly 90 × 54 mm.
- The global physical-card index belongs in the bottom-left corner, the last-modified date in the bottom-right corner, and the axis color in the top-right corner.
- Only prompts and keywords are allowed; keep answers and hints in the Markdown card.
