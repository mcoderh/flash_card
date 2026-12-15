# Physical card — A · `std::allocator`

- **Size:** 90 × 54 mm (9 × 5.4 cm)
- **Axis:** A — Build (colored corner)
- **Difficulty:** starter
- **Physical index:** P-006
- **Last modified:** 2026-12-15

## Front

```text
std::allocator

Define
default? stateless? raw storage vs objects? traits?
Implement
allocator<int> · traits::allocate/construct | string[2] | destroy/deallocate | vector default
Traps
deallocate != destroy · C++20 removals
allocate(0) · stateless · no pool state
```

## Back

```text
Recite
value_type · size_type · difference_type
allocate(n) · allocate_at_least^23^ · deallocate(p, n)
traits: allocate · construct · destroy · rebind
removed^20^: pointer · rebind · construct · destroy · void · ==
is_always_equal · propagate_move · EBO
Misc
container default · pmr · custom
align · n match · exception rollback
```

## Print notes

- Printable draft: `A-starter-allocator-002.card.html` (A4 sheet, two cards side by side).
- Print at **100% / actual size**, not “fit to page”.
- Cut on the dashed lines; each card body is exactly 90 × 54 mm.
- The global physical-card index belongs in the bottom-left corner, the last-modified date in the bottom-right corner, and the axis color in the top-right corner.
- Only prompts and keywords are allowed; keep answers and hints in the Markdown card.
