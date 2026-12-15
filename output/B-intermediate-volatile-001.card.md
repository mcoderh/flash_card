# Physical card — B · `volatile`

- **Size:** 90 × 54 mm (9 × 5.4 cm)
- **Axis:** B — Diagnose (colored corner)
- **Difficulty:** intermediate
- **Physical index:** P-010
- **Last modified:** 2026-12-15

## Front

```text
volatile

Define
cv qualifier? observable access? external change? atomic?
Implement
volatile int flag | auto drops · ref keeps |
volatile int* | volatile member | sig_atomic_t
Traps
not atomic · not fence · discard volatile UB
volatile int* vs int* volatile · top-level dropped
```

## Back

```text
Recite
volatile T · T volatile · const volatile
volatile T* · T* volatile · add allowed drop not
volatile member: this volatile X*
MMIO · sig_atomic_t · setjmp · not atomic
std::atomic · atomic_ref^20^ · release/acquire
Misc
no cache/elide · no ordering/sync · no RMW
++/-- volatile deprecated^20^ · pointer/ref keep cv
```

## Print notes

- Printable draft: `B-intermediate-volatile-001.card.html` (A4 sheet, two cards side by side).
- Print at **100% / actual size**, not “fit to page”.
- Cut on the dashed lines; each card body is exactly 90 × 54 mm.
- The global physical-card index belongs in the bottom-left corner, the last-modified date in the bottom-right corner, and the axis color in the top-right corner.
- Only prompts and keywords are allowed; keep answers and hints in the Markdown card.
