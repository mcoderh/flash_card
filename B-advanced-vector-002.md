---
axis: B
scenario: container-internals
syntax: std::vector
difficulty: advanced
status: draft
last_reviewed: 2026-12-12
---

# B — `std::vector` internals (advanced)

**Axis B — Diagnose.** This card separates what the standard guarantees from what a particular implementation happens to do. Prerequisite: `A-starter-vector-001.md`, basic move semantics, and a sanitizer workflow.

**Scope:** growth and capacity, reallocation and invalidation, `reserve` vs `resize`, moved-from state, `data()`/bounds, `vector<bool>`, `size_type` underflow, and exception-safety/allocator caveats. **Out of scope:** writing an allocator, reverse-engineering a specific standard library, ABI details, and debug-mode internals.

## 1. Define

`std::vector` is a contiguous owning buffer with `size()` live elements and room for `capacity()` elements; the standard fixes contiguity, complexity, invalidation, and exception guarantees, while growth factor, exact capacity, object layout, and the exact contents of a moved-from vector are not portable contracts.

## 2. Implement

Write a probe program that:

1. appends 20 integers to an empty `std::vector<int>` and records `capacity()` each time it changes, then prints the capacity sequence;
2. asserts contiguity for every element: `v.data() + i == &v[i]`;
3. reserves capacity for 100, asserts that `size()` is still 0 and `capacity() >= 100`, then appends 50 elements while checking whether the `data()` pointer moves before capacity is exhausted;
4. move-constructs a second vector from the first and records whether the destination reused the source buffer; then reuses the moved-from source safely;
5. verifies that `std::vector<bool>::operator[]` returns the proxy type, that proxy assignment writes through, and that a `bool` copy does not;
6. prints `sizeof(std::vector<int>)` and flags for the contiguity, reserve, move, and proxy observations.

Assert only portable guarantees; print implementation-specific observations instead of asserting them.

Reference implementation (write your own first):

```bash
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror \
    -fsanitize=address,undefined vector_internals.cpp -o vector_internals
./vector_internals
```

```cpp
// vector_internals.cpp
#include <cassert>
#include <cstddef>
#include <iostream>
#include <type_traits>
#include <utility>
#include <vector>

int main() {
    // 1. Growth policy is implementation-specific.
    std::vector<int> growth;
    std::vector<std::size_t> caps;
    for (int i = 0; i < 20; ++i) {
        const std::size_t before = growth.capacity();
        growth.push_back(i);
        if (growth.capacity() != before) caps.push_back(growth.capacity());
    }
    std::cout << "capacities:";
    for (std::size_t c : caps) std::cout << ' ' << c;
    std::cout << '\n';

    // 2. Contiguity is guaranteed.
    for (std::size_t i = 0; i < growth.size(); ++i) {
        assert(growth.data() + i == &growth[i]);
    }

    // 3. reserve changes capacity, not size.
    std::vector<int> reserved;
    reserved.reserve(100);
    assert(reserved.empty());
    assert(reserved.capacity() >= 100);
    int* p = reserved.data();
    bool no_realloc = true;
    for (int i = 0; i < 50; ++i) {
        reserved.push_back(i);
        if (reserved.data() != p) no_realloc = false;
    }
    assert(reserved.size() == 50);

    // 4. Move construction usually steals the buffer.
    std::vector<int> source{1, 2, 3};
    int* old = source.data();
    std::vector<int> moved = std::move(source);
    const bool stole = (moved.data() == old);
    assert(moved.size() == 3);
    source.clear();
    source.push_back(42);               // moved-from is valid but unspecified

    // 5. vector<bool> is a proxy specialization.
    std::vector<bool> bits{true, false};
    static_assert(std::is_same_v<decltype(bits[0]), std::vector<bool>::reference>);
    bool value = bits[0];
    bits[0] = false;
    assert(bits[0] == false);
    assert(value == true);

    std::cout << "sizeof(vector<int>)=" << sizeof(std::vector<int>) << '\n';
    std::cout << "contiguous=yes\n";
    std::cout << "reserve_no_realloc=" << (no_realloc ? "yes" : "no") << '\n';
    std::cout << "move_stole_buffer=" << (stole ? "yes" : "no") << '\n';
    std::cout << "vector_bool_proxy=yes\n";
}
```

Expected output on this machine (GCC 15.2, libstdc++; growth/sizeof/move-steal are observations, not contracts):

```text
capacities: 1 2 4 8 16 32
sizeof(vector<int>)=24
contiguous=yes
reserve_no_realloc=yes
move_stole_buffer=yes
vector_bool_proxy=yes
```

If `capacities` starts `1 2 4 8 …` on your implementation, that is libstdc++'s growth policy, not a rule you may rely on. The guaranteed part is amortized O(1) `push_back`, not the exact sequence.

## 3. Recite

### Guaranteed vs implementation-specific

| Property | Contract |
|---|---|
| Elements are contiguous | Guaranteed: `data() + i == &v[i]` |
| `push_back` is amortized O(1) | Guaranteed |
| Exact growth factor and capacity | Not specified |
| `reserve(n)` → `capacity() >= n` | Guaranteed; exact `n` is not |
| Reallocation invalidates all pointers/references/iterators | Guaranteed |
| `clear()` keeps capacity | Guaranteed; it does not reallocate |
| `shrink_to_fit()` reduces capacity | Non-binding request |
| `vector<bool>` is a proxy specialization | Guaranteed |
| `sizeof(vector)` and object layout | Implementation-defined |
| Moved-from contents | Valid but unspecified |

## 4. Traps

### Trap 1 — exact capacity is not a contract

```cpp
std::vector<int> v;
v.reserve(10);
assert(v.capacity() >= 10);   // guaranteed
assert(v.capacity() == 10);   // may fail on another implementation
```

**Why:** `reserve(n)` guarantees capacity at least `n`; it does not promise exactly `n`, and the growth policy is not specified. Code must depend on `capacity() >= needed`, never on a particular capacity value.

### Trap 2 — reallocation invalidates every pointer, reference, and iterator

Complete file:

```cpp
#include <iostream>
#include <vector>

int main() {
    std::vector<int> v{1, 2, 3};
    int* p = v.data();
    v.push_back(4);            // may reallocate
    std::cout << p[0] << '\n'; // dangling if it did
}
```

```bash
g++ -std=c++20 -g -fsanitize=address -fno-omit-frame-pointer \
    vector_dangling.cpp -o vector_dangling
./vector_dangling
```

ASan reports a heap-use-after-free.

**Why:** `push_back` may allocate a new buffer, move the elements, and free the old one; every pointer, reference, and iterator into the old buffer is invalidated. Reacquire them after the mutation or `reserve` enough capacity first.

### Trap 3 — `reserve` does not create elements

```cpp
std::vector<int> v;
v.reserve(10);
assert(v.empty());     // size is still 0
v[0] = 1;              // UB: no element exists
```

**Why:** `reserve` allocates raw storage but does not construct elements; `resize(10)` is what creates live elements. Writing through `v.data()[0]` is also UB, and ASan may not catch it because the bytes are allocated — allocated storage is not the same as a live object.

### Trap 4 — a moved-from vector is valid but unspecified

```cpp
std::vector<int> v{1, 2, 3};
std::vector<int> w = std::move(v);

// Do not assume v.empty(), v.size() == 0, or v.data() == nullptr.
v.clear();             // valid
v.push_back(42);       // valid
```

**Why:** the standard leaves the moved-from vector in a valid but unspecified state; an implementation may empty it, but portable code may only assign, clear, or destroy it before reuse. Move assignment with unequal stateful allocators may also not steal the buffer.

### Trap 5 — `vector<bool>` is a proxy specialization

```cpp
std::vector<bool> bits{true, false};
// bool& r = bits[0];                  // error: proxy, not bool&
std::vector<bool>::reference x = bits[0];
x = false;                              // writes through
bool value = bits[0];                   // real bool copy
assert(bits[0] == false);
assert(value == false);
```

**Why:** `vector<bool>` packs bits and `operator[]` returns a proxy class; there is no `bool&` or `bool*` view. Use `bool` when you need a value, `std::vector<char>` when you need ordinary byte elements, and `std::bitset` for fixed-size bits.

### Trap 6 — a throwing move makes reallocation copy

```cpp
struct ThrowingMove {
    ThrowingMove() = default;
    ThrowingMove(const ThrowingMove&) { std::cout << "copy\n"; }
    ThrowingMove(ThrowingMove&&) noexcept(false) { std::cout << "move\n"; }
};

std::vector<ThrowingMove> v;
v.reserve(1);
v.emplace_back();
v.emplace_back();      // reallocation prints "copy"
```

**Why:** reallocation follows the `move_if_noexcept` policy: if `T` is copy-constructible and its move constructor can throw, the vector copies to preserve the strong guarantee. Mark moves `noexcept` when they cannot throw.

### Trap 7 — `operator[]` and `data()` are unchecked; `data()` is not an emptiness test

```cpp
std::vector<int> v{1, 2, 3};
std::cout << v[3] << '\n';      // UB: operator[] does not check
std::cout << v.at(3) << '\n';   // throws std::out_of_range
int* p = v.data();
std::cout << p[3] << '\n';      // same out-of-bounds access
```

Complete ASan file:

```cpp
#include <iostream>
#include <vector>

int main() {
    std::vector<int> v{1, 2, 3};
    int* p = v.data();
    std::cout << p[3] << '\n';   // heap-buffer-overflow
}
```

```bash
g++ -std=c++20 -g -fsanitize=address -fno-omit-frame-pointer \
    vector_bounds_advanced.cpp -o vector_bounds_advanced
./vector_bounds_advanced
```

ASan reports a heap-buffer-overflow. A hardened standard library may abort `v[3]` with an assertion before ASan sees it; that is a safety net, not a guarantee.

`data()` is also not an emptiness test:

```cpp
std::vector<int> v;
v.reserve(10);
assert(v.empty());
assert(v.data() != nullptr);   // true here; not guaranteed
```

**Why:** `operator[]` and `data()[i]` assume a valid index; `.at()` checks and throws. `data()` may be non-null when `size() == 0` (after `reserve` or `clear`), and may be null for a default-constructed vector; use `empty()`. The valid range is `[data(), data() + size())`; accessing beyond `size()` is UB even when `i < capacity()`.

### Trap 8 — `size()` is unsigned; `size() - 1` wraps on an empty vector

```cpp
std::vector<int> v;                              // empty
std::vector<int>::size_type n = v.size() - 1;    // wraps
assert(n == std::numeric_limits<std::vector<int>::size_type>::max());
```

**Why:** `size()` returns an unsigned `size_type`, so `0 - 1` wraps instead of producing -1; a loop like `for (std::size_t i = 0; i < v.size() - 1; ++i)` then has a huge bound and indexes out of bounds. Fix with `!v.empty()`, `std::ssize(v)` (C++20, `<iterator>`), or `i + 1 < v.size()`.

## 5. Misc

### Capacity and element lifetime

- Use `reserve(n)` when the final size is known; it changes capacity only.
- Use `resize(n)` to create or destroy live elements; new elements are value-initialized (`T{}`), or use `resize(n, value)`.
- Do not encode the growth sequence (`1,2,4,8…` or `1.5×`) in logic; measure it only in tests or benchmarks.
- `clear()` destroys elements but retains capacity; `shrink_to_fit()` may or may not release memory.
- `reserve` throws `std::length_error` if `n > max_size()` and `std::bad_alloc` if allocation fails; `max_size()` is implementation-specific.

### Pointers, references, and iterators

- Reacquire pointers, references, and iterators after any operation that can reallocate: `push_back`, `emplace_back`, `resize`, `reserve`, `insert`.
- `reserve` itself invalidates everything if it reallocates; it is not a "safe point" just because it does not change `size()`.
- `data()` is not an emptiness test; use `empty()`.
- `erase`/`insert` in the middle invalidate iterators and references at or after the operation point; `erase` does not reduce capacity.

### Move, allocator, and exception safety

- Move construction normally steals the buffer; move assignment steals only when allocators permit it (or propagate). With unequal stateful allocators it may move element by element.
- A moved-from vector is valid but unspecified; assign, clear, or destroy it before relying on its contents.
- `push_back` and `reserve` provide the strong guarantee except when a non-CopyInsertable `T` has a throwing move constructor; `move_if_noexcept` is why marking moves `noexcept` matters.
- `emplace_back` constructs in place and can avoid a temporary; `push_back` is clearer when you already have a `T`. Prefer `emplace_back` when constructing from arguments is the point.

### libstdc++ layer map (implementation-specific)

`std::vector` is split across three files:

```text
<vector>                         // public umbrella header
  ├── bits/stl_vector.h          // class layout + inline members
  ├── bits/vector.tcc            // out-of-line template algorithms
  └── bits/stl_bvector.h         // vector<bool> specialization
```

The layering of `bits/stl_vector.h`:

```text
stl_vector.h
├── preprocessor / ABI / feature plumbing
├── _Vector_base                 // ownership + allocation lifecycle
│   ├── _Vector_impl             // allocator + pointer trio
│   │   ├── _Tp_alloc_type       // rebound allocator (base)
│   │   └── _Vector_impl_data    // layout
│   │       ├── _M_start
│   │       ├── _M_finish
│   │       └── _M_end_of_storage
│   └── _M_allocate / _M_deallocate / _M_create_storage
├── vector                       // public container semantics
│   ├── typedefs and static_asserts
│   ├── construct/copy/destroy/assign
│   ├── iterators
│   ├── capacity
│   ├── element/data access
│   ├── modifiers
│   └── private growth/erase helpers
├── deduction guides
├── non-member comparison, swap, and variant helper
└── namespace close
```

Reading order: `_Vector_impl_data` (three-pointer invariant) → `_Vector_impl` (allocator + pointers) → `_Vector_base` (allocation/lifetime) → `vector` typedefs and special members → capacity and access → modifiers and the growth path → `bits/vector.tcc` for out-of-line algorithms → API glue.

### When not to rely on internals

- Portable code uses only the standard guarantees; implementation probes belong in tests, benchmarks, or diagnostics, not production logic.
- Never `memcpy`/`memset` a vector or assume it is exactly three pointers; the object representation is not a contract.
- Use `std::vector<char>` or `std::bitset` instead of `vector<bool>` when you need real element references or a contiguous bool array.
- Do not cache `data()` or iterators across mutations; this is the most common production bug this card targets.

### Assessment

Review means re-performing these, not re-reading the card.

- [ ] From an empty file, implement the probe spec in section 2 without looking; before compiling, label each printed line as a guarantee or an implementation observation; compile with `-std=c++20 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined`; the guarantees pass.
- [ ] List five vector properties that are guaranteed and five that are implementation-specific or unspecified; no code may depend on the latter.
- [ ] Reproduce Trap 2 under ASan; show the heap-use-after-free; fix it once with `reserve` and once by reacquiring the pointer.
- [ ] Reproduce Trap 3; explain why `reserve(10)` leaves `size() == 0`, and why `data()[0]` can evade ASan while still being UB.
- [ ] Demonstrate Trap 4: move a vector, then show valid reuse of the source without assuming it is empty.
- [ ] Demonstrate Trap 5; explain why `bool&` fails, what the proxy does on assignment, and when to use `vector<char>` or `bitset` instead.
- [ ] Reproduce Trap 6; explain `move_if_noexcept` and the strong guarantee, then change the move to `noexcept` and show the output change.
- [ ] Reproduce Trap 7: show `v[3]` is UB, `.at(3)` throws, and `data()[3]` triggers ASan; explain why `data()` cannot test emptiness.
- [ ] Reproduce Trap 8 on an empty vector and show two correct fixes: an `empty()` check, and either `std::ssize(v)` or an `i + 1 < v.size()` loop.
- [ ] Review a function that caches `data()` or an iterator across `push_back`; identify the invalidation bug and propose the fix.
- [ ] 20-minute closed-book: write a capacity-growth probe and a move-steal probe that print observations without asserting non-portable behavior.
