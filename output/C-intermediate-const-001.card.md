# Physical card — C · `const`

- **Size:** 90 × 54 mm (9 × 5.4 cm)
- **Axis:** C — Judge (colored corner)
- **Difficulty:** intermediate
- **Physical index:** P-009
- **Last modified:** 2026-12-15

## Front

```text
const

Define
cv qualifier? non-modifiable path? types? members? constexpr?
Implement
const/pointer static_assert | const_cast safe |
Box const overload · mutable | as_const | const vs constexpr
Traps
const_cast UB · const move copies · shallow pointer
by-value const ignored · const != constexpr
```

## Back

```text
Recite
const T · const T* · T* const · const T* const
const T& · rvalue bind · this const X*
mutable · const overload · std::as_const^17^
const vs constexpr · top-level vs low-level
Misc
API read-only · return T not const T · move
is_const · remove_const^11^ · no deep const
```

## Print notes

- Printable draft: `C-intermediate-const-001.card.html` (A4 sheet, two cards side by side).
- Print at **100% / actual size**, not “fit to page”.
- Cut on the dashed lines; each card body is exactly 90 × 54 mm.
- The global physical-card index belongs in the bottom-left corner, the last-modified date in the bottom-right corner, and the axis color in the top-right corner.
- Only prompts and keywords are allowed; keep answers and hints in the Markdown card.
