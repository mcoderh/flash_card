---
axis: A
scenario: dynamic-array
syntax: std::vector
difficulty: starter
status: draft
last_reviewed: 2026-12-12
---

# A — `std::vector` (owning dynamic array)

**Axis A — Build.** Scope: `std::vector<int>` as an owning sequence — construction, `push_back`, `size`/`empty`, `capacity`/`reserve`, `operator[]`/`.at()`, range-for, `clear`, and copy semantics. Out of scope: allocators, growth-factor details, iterator invalidation, `vector<bool>`, exception guarantees, and template internals.

## 1. One-sentence definition

`std::vector<T>` is a contiguous, dynamically sized sequence that owns its elements: it keeps `size()` live elements in a block with room for `capacity()` elements, grows by allocating a larger block and moving the elements into it when needed, and destroys the elements and frees the block in its destructor.

## 2. Minimal runnable example

Write this from an empty file, predict every assertion before compiling, then build it with sanitizers:

```bash
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror \
    -fsanitize=address,undefined vector_minimal.cpp -o vector_minimal
./vector_minimal
```

```cpp
// vector_minimal.cpp
#include <cassert>
#include <iostream>
#include <type_traits>
#include <vector>

int main() {
    std::vector<int> v;                 // empty
    assert(v.empty());
    assert(v.size() == 0);

    std::vector<int> w{4, 5, 6};        // initializer-list construction
    assert(w.size() == 3);
    assert(w[2] == 6);

    v.push_back(10);
    v.push_back(20);
    v.push_back(30);
    assert(v.size() == 3);
    assert(v[0] == 10);
    assert(v.at(2) == 30);

    int sum = 0;
    for (int x : v) sum += x;
    assert(sum == 60);

    v[1] = 21;
    assert(v[1] == 21);

    v.reserve(10);
    assert(v.capacity() >= 10);
    assert(v.size() == 3);

    v.clear();
    assert(v.empty());
    assert(v.size() == 0);
    assert(v.capacity() >= 10);         // clear() keeps capacity

    static_assert(std::is_same_v<std::vector<int>::value_type, int>);
    static_assert(std::is_same_v<decltype(v.size()), std::vector<int>::size_type>);
    static_assert(std::is_same_v<decltype(v[0]), int&>);
    static_assert(std::is_same_v<decltype(v.at(0)), int&>);

    std::cout << "size=" << v.size() << '\n';
    std::cout << "empty=" << std::boolalpha << v.empty() << '\n';
}
```

Expected output:

```text
size=0
empty=true
```

The `static_assert`s verify the types; the `assert`s verify behavior. `size() == 0` and `empty() == true` after `clear()` are the visible final state.

## 3. Counterexamples / common traps

Each snippet is a fragment unless marked complete. Compile the complete ones and observe the failure; do not just read the explanation.

### Trap 1 — `operator[]` does not check bounds; `.at()` does

```cpp
std::vector<int> v{1, 2, 3};
std::cout << v[3] << '\n';      // UB: no bounds check
std::cout << v.at(3) << '\n';   // throws std::out_of_range
```

**Why:** `operator[]` assumes `0 <= index < size()`; violating that is undefined behavior. `.at()` checks the index and throws `std::out_of_range`, so use it when you have not proven the index valid.

The throwing form is deterministic:

```cpp
#include <iostream>
#include <stdexcept>
#include <vector>

int main() {
    std::vector<int> v{1, 2, 3};
    try {
        std::cout << v.at(3) << '\n';
    } catch (const std::out_of_range&) {
        std::cout << "caught out_of_range\n";
    }
}
```

To see the memory bug under AddressSanitizer, access the same out-of-bounds slot through the contiguous buffer:

```cpp
#include <iostream>
#include <vector>

int main() {
    std::vector<int> v{1, 2, 3};
    int* p = v.data();
    std::cout << p[3] << '\n';   // same bug, visible to ASan
}
```

```bash
g++ -std=c++20 -g -fsanitize=address -fno-omit-frame-pointer \
    vector_bounds.cpp -o vector_bounds
./vector_bounds
```

ASan reports a heap-buffer-overflow. A hardened standard library may abort the `v[3]` form with an internal assertion before ASan sees it; that assertion is a safety net, not a language guarantee.

### Trap 2 — `size()` is unsigned; `size() - 1` wraps on an empty vector

```cpp
std::vector<int> v;                              // empty
std::vector<int>::size_type n = v.size() - 1;    // wraps to the largest value
assert(n == std::numeric_limits<std::vector<int>::size_type>::max());
```

**Why:** `size()` returns an unsigned `size_type`, so subtracting 1 from 0 wraps instead of producing -1. A loop like `for (std::size_t i = 0; i < v.size() - 1; ++i)` therefore has a huge upper bound and indexes out of bounds.

Fixes: check `!v.empty()` before subtracting, use `std::ssize(v)` (C++20, `<iterator>`) when you need a signed size, or write the loop as `for (std::size_t i = 0; i + 1 < v.size(); ++i)`.

### Trap 3 — copying a vector copies every element

```cpp
std::vector<int> v{1, 2, 3};
std::vector<int> w = v;   // deep copy: O(n)
w[0] = 99;
assert(v[0] == 1);        // original unchanged
assert(w[0] == 99);
```

**Why:** `std::vector` has value semantics; its copy constructor allocates a new buffer and copies every element. Passing a vector by value does the same thing, which is why read-only parameters should be `const std::vector<T>&` (the next card).

## 4. Judgment rules

### Choose the container

| Need | Use | Reason |
|---|---|---|
| Size unknown until runtime; owns its elements | `std::vector<T>` | Grows automatically, contiguous, value semantics |
| Size fixed and known at compile time | `std::array<T, N>` | No dynamic allocation of its own; size is part of the type |
| Non-owning view over existing memory | `std::span<T>` (later) | No copy, no ownership |
| C API boundary | `.data()` and `.size()` | The API speaks pointer + length |

### Access and traverse

- Use `v[i]` only when you have proven `0 <= i < v.size()`; otherwise use `v.at(i)` and handle `std::out_of_range`.
- Check `!v.empty()` before `v.front()`, `v.back()`, or any `size() - 1` arithmetic.
- Prefer range-for for whole-container traversal: `for (const int& x : v)` to read without copies; `for (int& x : v)` to mutate.
- Use an index loop only when you need the index or a non-default step. For a reverse loop, use `std::ssize(v)` or reverse iterators, not `v.size() - 1` on an unchecked vector.

### Size, capacity, and lifetime

- `size()` is the number of live elements; `capacity()` is how many could fit before reallocation. Only indices below `size()` are valid.
- `reserve(n)` changes capacity, not size; use it before a known number of `push_back` calls to avoid repeated reallocations.
- `clear()` destroys all elements and leaves capacity unchanged; `shrink_to_fit()` is a non-binding request to reduce capacity.
- Copying is O(n); moving is cheap and leaves the source valid but unspecified (usually empty). Do not keep using a moved-from vector except to assign, clear, or destroy it.
- Do not keep a reference or pointer to an element across `push_back`, `reserve`, or `resize`: the buffer may move. This is iterator invalidation; treat it as an advanced topic for now.

### Pass and return

- Read-only parameter: `const std::vector<T>&` — no copy, no mutation.
- Mutating parameter: `std::vector<T>&` — the caller sees the changes.
- By value: only when you need an independent copy, or when you intend to move/sink the argument.
- Return by value: normal; the compiler can elide or move the buffer.

### When not to use `vector`

- Fixed-size, compile-time-known data: `std::array` is simpler and avoids allocation.
- Non-owning views: `std::span` or a pointer + length, once you have learned them.
- Key-based lookup: `std::map`/`std::unordered_map`, not a linear scan of a vector.
- `vector<bool>`: a packed specialization with proxy references; use `std::vector<char>` if a byte-sized element is acceptable, or `std::bitset` for fixed-size bits. This is deliberately out of scope for this card.

## 5. Acceptance criteria

Review means re-performing these, not re-reading the card.

- [ ] From an empty file, write `vector_minimal.cpp` without looking; predict every assertion and the output; compile with `-std=c++20 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined`; all assertions pass and the output matches.
- [ ] Explain the difference between `size()` and `capacity()`, and state exactly what `reserve(10)`, `clear()`, and `shrink_to_fit()` do to each.
- [ ] Reproduce Trap 1: show that `v[3]` is UB and that `.at(3)` throws `std::out_of_range`; run the `.data()[3]` variant under ASan and capture the heap-buffer-overflow report.
- [ ] Reproduce Trap 2 on an empty vector and show two correct fixes: an `empty()` check, and either `std::ssize(v)` or an `i + 1 < v.size()` loop.
- [ ] Reproduce Trap 3 and explain why `w[0] = 99` does not change `v`, and why passing a vector by value is expensive.
- [ ] Given three scenarios, choose `std::vector`, `std::array`, or a C array and justify each choice with one rule.
- [ ] Write `int sum(const std::vector<int>& v)` from scratch and explain why the parameter is `const&` rather than by value.
- [ ] In a real program, find an unchecked `v[i]` whose index is not proven valid; replace it with `.at(i)` or add the proof.
- [ ] State the exact type of `v.size()` and explain why `v.size() - 1` is dangerous for an empty vector.
- [ ] 10-minute closed-book exercise: read integers into a vector, print their sum, minimum, and maximum, and handle empty input without reading `v[0]`.
