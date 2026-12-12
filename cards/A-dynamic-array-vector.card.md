# Physical card — A · `std::vector`

- **Size:** 90 × 54 mm (9 × 5.4 cm)
- **Axis:** A — Build (blue corner)
- **Difficulty:** starter
- **Source:** `A-dynamic-array-vector.md`
- **Status:** draft — do not finalize until the Markdown card's acceptance criteria pass.

## Front

```text
Axis A · Build · Starter

std::vector<int>

From memory:
1. create {1, 2, 3}
2. push_back(4)
3. print every element

Then answer:
size() vs capacity()?
```

## Back

```text
Axis A · Build · Starter

std::vector<int> v{1, 2, 3};
v.push_back(4);
for (int x : v) std::cout << x;

size = live elements.
capacity = allocated slots.
reserve(n): capacity only.
clear(): size 0, capacity kept.
[] unchecked; .at(i) throws.
```

## Print notes

- Printable draft: `A-dynamic-array-vector.card.html` (A4 sheet, two cards side by side).
- Print at **100% / actual size**, not “fit to page”.
- Cut on the dashed lines; each card body is exactly 90 × 54 mm.
- The source filename belongs in the bottom-left corner, and the axis color in the top-right corner.
- If the back feels crowded after the acceptance criteria pass, split this into two physical cards:
  1. **Build:** create, `push_back`, range-for traversal.
  2. **Judge:** `size` vs `capacity`, `reserve`, `clear`, bounds checking.
