# Physical card — A · `std::advance`

- **Size:** 90 × 54 mm (9 × 5.4 cm)
- **Axis:** A — Build (colored corner)
- **Difficulty:** intermediate
- **Physical index:** P-008
- **Last modified:** 2026-12-15

## Front

```text
std::advance

Define
iterator by n? returns? category? negative?
Implement
my_advance tag dispatch | vector · list · forward_list | negative · next/prev | static_assert
Traps
void return · negative on forward · output
past-end · O(n) loop · stale iterator
```

## Back

```text
Recite
advance(it&, n) -> void · constexpr^17^
input/forward: n >= 0 · ++ loop O(n)
bidirectional: ±n · -- loop O(|n|)
random access: it += n · O(1)
next^11^ · prev^11^ · distance · ranges::advance^20^
Misc
no bounds check · invalidation · iterator_traits
prefer += · incremental walk · concept dispatch
```

## Print notes

- Printable draft: `A-intermediate-advance-001.card.html` (A4 sheet, two cards side by side).
- Print at **100% / actual size**, not “fit to page”.
- Cut on the dashed lines; each card body is exactly 90 × 54 mm.
- The global physical-card index belongs in the bottom-left corner, the last-modified date in the bottom-right corner, and the axis color in the top-right corner.
- Only prompts and keywords are allowed; keep answers and hints in the Markdown card.
