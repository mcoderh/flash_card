# Physical card — A · `std::vector`

- **Size:** 90 × 54 mm (9 × 5.4 cm)
- **Axis:** A — Build (blue corner)
- **Difficulty:** starter
- **Physical index:** P-001
- **Last modified:** 2026-12-13

## Front

```text
std::vector

Define
owning · contiguous · dynamic · size vs capacity?

Implement
create {1, 2, 3}; append 4 | size/capacity; reserve; clear | access; traverse; copy/move

Traps
empty · [] · size()-1 · reserve/resize
copy · dangling · vector<bool> proxy
```

## Back

```text
Recite

constructors · n · n+x · init-list^11^ · range
copy / move^11^
size · empty · capacity · reserve · shrink_to_fit^11^
push_back · pop_back · resize · clear
[] · at · front · back · data
begin/end · range-for
copy · move^11^
emplace^11^ · emplace_back^11^
cbegin/cend^11^ · crbegin/crend^11^
std::erase/erase_if^20^ · <=>^20^

Misc
allocators · exception safety · ABI · debug
```

## Print notes

- Printable draft: `A-starter-vector-001.card.html` (A4 sheet, two cards side by side).
- Print at **100% / actual size**, not “fit to page”.
- Cut on the dashed lines; each card body is exactly 90 × 54 mm.
- The global physical-card index belongs in the bottom-left corner, the last-modified date in the bottom-right corner, and the axis color in the top-right corner.
- If the back side feels crowded after every core API has been used from memory, split this into two physical cards:
  1. **Build:** create, `push_back`, range-for traversal.
  2. **Judge:** `size` vs `capacity`, `reserve`, `clear`, bounds checking.
- The full API map stays in `A-starter-vector-001.md`; the physical card carries only question/keyword prompts, not answers or rules.
