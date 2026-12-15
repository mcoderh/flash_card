---
axis: B
scenario: iterator-traits
syntax: std::iterator
difficulty: intermediate
status: draft
last_reviewed: 2026-12-14
---

# B — `std::iterator` (deprecated iterator base)

**Axis B — Diagnose.** Prerequisite: basic iterators, `std::iterator_traits`, templates, and the C++20 iterator concepts. Scope: what `std::iterator` was for, its five member typedefs, why it is deprecated since C++17, how to replace it with direct typedefs or an `iterator_traits` specialization, and how legacy tags interact with C++20 `iterator_concept`. **Out of scope:** implementing full containers, writing iterator adaptors, ranges views, and the complete iterator concept hierarchy.

## 1. Define

`std::iterator<Category, T, Distance = std::ptrdiff_t, Pointer = T*, Reference = T&>` is a convenience base class that injects the five legacy iterator member types — `iterator_category`, `value_type`, `difference_type`, `pointer`, and `reference` — into a custom iterator; it is deprecated since C++17, provides no iterator operations of its own, and should be replaced by declaring those five aliases directly on the iterator type (or specializing `std::iterator_traits` when the aliases cannot be added).

## 2. Implement

Write a program that:

1. defines a small `IntRange` type whose nested `Iterator` is a forward iterator over `const int*`;
2. declares the five legacy iterator typedefs directly on `Iterator` — without inheriting from `std::iterator`;
3. verifies through `std::iterator_traits` that all five aliases are visible;
4. verifies with `std::forward_iterator` that the C++20 concept accepts the iterator;
5. uses `std::find` through the iterator pair and a range-based for loop over the range;
6. prints the found value, the sum, and the concept observation.

Reference implementation (write your own first):

```bash
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror \
    -fsanitize=address,undefined iterator_minimal.cpp -o iterator_minimal
./iterator_minimal
```

```cpp
// iterator_minimal.cpp
#include <algorithm>
#include <cassert>
#include <concepts>
#include <cstddef>
#include <iostream>
#include <iterator>
#include <type_traits>

struct IntRange {
    struct Iterator {
        using iterator_category = std::forward_iterator_tag;
        using value_type = int;
        using difference_type = std::ptrdiff_t;
        using pointer = const int*;
        using reference = const int&;

        const int* p = nullptr;

        Iterator() = default;
        explicit Iterator(const int* ptr) : p(ptr) {}

        reference operator*() const { return *p; }
        Iterator& operator++() { ++p; return *this; }
        Iterator operator++(int) { auto old = *this; ++p; return old; }
        friend bool operator==(Iterator, Iterator) = default;
    };

    const int* first;
    const int* last;

    Iterator begin() const { return Iterator{first}; }
    Iterator end() const { return Iterator{last}; }
};

int main() {
    const int data[] = {3, 1, 4, 1, 5};
    IntRange r{std::begin(data), std::end(data)};
    using It = IntRange::Iterator;
    using Traits = std::iterator_traits<It>;

    static_assert(std::is_same_v<Traits::iterator_category, std::forward_iterator_tag>);
    static_assert(std::is_same_v<Traits::value_type, int>);
    static_assert(std::is_same_v<Traits::difference_type, std::ptrdiff_t>);
    static_assert(std::is_same_v<Traits::pointer, const int*>);
    static_assert(std::is_same_v<Traits::reference, const int&>);
    static_assert(std::forward_iterator<It>);

    auto it = std::find(r.begin(), r.end(), 4);
    assert(it != r.end() && *it == 4);

    int sum = 0;
    for (int x : r) sum += x;

    std::cout << "found=" << *it << '\n';
    std::cout << "sum=" << sum << '\n';
    std::cout << "forward_iterator=yes\n";
}
```

Expected output (GCC 15.2, libstdc++):

```text
found=4
sum=14
forward_iterator=yes
```

The key point is that the five typedefs are all the old base class did; once the iterator declares them itself, `std::iterator_traits<It>` works and C++20 concepts can inspect the associated types and operations.

## 3. Recite

### What `std::iterator` injected

```cpp
template<class Category,
         class T,
         class Distance = std::ptrdiff_t,
         class Pointer = T*,
         class Reference = T&>
struct iterator {
    using iterator_category = Category;
    using value_type = T;
    using difference_type = Distance;
    using pointer = Pointer;
    using reference = Reference;
};
```

| Member type | Value from `std::iterator` | Purpose |
|---|---|---|
| `iterator_category` | `Category` | Legacy traversal tag used by tag-dispatched algorithms and `std::iterator_traits` |
| `value_type` | `T` | Type obtained by dereferencing the iterator (use `void` for output iterators) |
| `difference_type` | `Distance` | Signed type for iterator distances |
| `pointer` | `Pointer` | Pointer type for the iterated element |
| `reference` | `Reference` | Reference type returned by `operator*` |

`std::iterator` had no constructors, data members, or operators; it was a typedef bundle you inherited from.

### Why it is deprecated

- It only saves five alias declarations; writing them directly is clearer and gives the iterator control over `iterator_concept` (C++20).
- It was deprecated in C++17; libstdc++ still provides it with a `-Wdeprecated-declarations` warning, but portable new code should not depend on it.
- It cannot express C++20 concepts: concepts inspect expressions and associated types, not base classes.
- It cannot add `iterator_concept`, so C++20-only iterators or iterators whose modern concept differs from the legacy tag need their own alias.

### Replacement map

| Old pattern | Modern replacement |
|---|---|
| `struct It : std::iterator<Cat, T, Diff, Ptr, Ref> {}` | Declare `iterator_category`, `value_type`, `difference_type`, `pointer`, `reference` directly in `It` |
| Override traversal for ranges concepts | Add `using iterator_concept = ...;` in `It` (C++20) |
| Need traits for a type you cannot modify | Specialize `std::iterator_traits<MyIter>` for your user-defined iterator type |
| Legacy algorithms use category tags | Keep `iterator_category` accurate for the operation set the iterator implements |
| C++20 ranges concepts | Implement the operations each concept requires; keep `iterator_concept` and `iterator_category` consistent |

`std::iterator_traits<I>` is the interface algorithms use; `std::iterator` was only an optional helper for supplying its inputs. The trait itself is not deprecated.

## 4. Traps

Each snippet is a fragment unless marked complete: wrap it in a function and add the headers it uses. Do not just read these; compile them and observe.

### Trap 1 — `std::iterator` triggers deprecation warnings in C++17 and later

Complete file:

```cpp
#include <iterator>

struct LegacyForward : std::iterator<std::forward_iterator_tag, int> {};

int main() {}
```

```bash
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror \
    legacy_iterator.cpp -o legacy_iterator
```

libstdc++ reports:

```text
warning: template<class Category, class T, ...> struct std::iterator is deprecated [-Werror=deprecated-declarations]
```

**Why:** the base class was deprecated in C++17. Replace the inheritance with direct `using` declarations inside the iterator; that removes the warning and does not change `std::iterator_traits` behavior.

### Trap 2 — inheriting from `std::iterator` does not make an iterator

```cpp
#include <concepts>
#include <iterator>

struct Bad : std::iterator<std::forward_iterator_tag, int> {};

static_assert(!std::forward_iterator<Bad>);
```

**Why:** the base supplies typedefs only; `Bad` still has no `operator*`, `operator++`, post-increment, or equality comparison. `std::forward_iterator` checks the operations and semantics, not whether the type inherits from a helper class. The deprecation warning from Trap 1 also applies to this snippet.

### Trap 3 — an iterator with operations but no typedefs breaks traits and concepts

```cpp
#include <concepts>
#include <iterator>

struct BareIter {
    const int* p = nullptr;
    const int& operator*() const { return *p; }
    BareIter& operator++() { ++p; return *this; }
    bool operator==(const BareIter&) const = default;
};

static_assert(!std::input_iterator<BareIter>);
// std::iterator_traits<BareIter>::value_type  // ill-formed: no value_type
```

**Why:** `std::iterator_traits` and the C++20 `indirectly_readable` machinery need associated types such as `value_type` and `difference_type`. A raw pointer gets these from the pointer partial specialization; a custom class iterator must supply them (or specialize `std::iterator_traits`). Missing `value_type` also breaks algorithms that derive a temporary value type from the iterator.

### Trap 4 — `iterator_category` and `iterator_concept` can disagree

```cpp
struct Mismatched {
    using iterator_category = std::forward_iterator_tag;
    using iterator_concept = std::input_iterator_tag;
    using value_type = int;
    using difference_type = std::ptrdiff_t;
    using pointer = const int*;
    using reference = const int&;
    const int* p = nullptr;

    const int& operator*() const { return *p; }
    Mismatched& operator++() { ++p; return *this; }
    Mismatched operator++(int) { auto old = *this; ++p; return old; }
    friend bool operator==(Mismatched, Mismatched) = default;
};

static_assert(std::is_same_v<std::iterator_traits<Mismatched>::iterator_category,
                             std::forward_iterator_tag>);
static_assert(!std::forward_iterator<Mismatched>);  // uses iterator_concept
static_assert(std::input_iterator<Mismatched>);
```

**Why:** C++20 concepts choose `iterator_concept` when it exists and fall back to `iterator_category` otherwise, while legacy algorithms and `std::iterator_traits::iterator_category` still use the legacy tag. If the two aliases disagree, ranges code and legacy code see different categories. Declare `iterator_category` for the legacy tag and `iterator_concept` only when it adds accurate information; keep them derived from the same actual operation set.

## 5. Misc

### Writing a custom iterator

- Declare the five legacy aliases (`iterator_category`, `value_type`, `difference_type`, `pointer`, `reference`) directly; do not inherit from `std::iterator`.
- Provide `iterator_concept` (C++20) when you want ranges algorithms to see a category that differs from `iterator_category` or when you only target C++20 concepts; for most simple iterators the legacy tag is enough for fallback.
- Implement the operations required by the category you claim: at minimum `operator*`, pre-increment, and equality for forward iteration; add post-increment, decrement, arithmetic, indexing, or comparison only as the category requires.
- `value_type` should be the element type, `reference` what `operator*` returns, `difference_type` a signed integer type, and `pointer` an appropriate pointer or pointer-like type.
- Default-constructible iterators are needed for `std::forward_iterator` and for forward-or-stronger legacy iterator requirements.
- If you cannot add nested aliases to a third-party type, specialize `std::iterator_traits<MyType>` in namespace `std` for that user-defined type; do not specialize for fundamental types or pointers.

### Legacy traits vs C++20 concepts

- `std::iterator_traits` remains the compatibility layer used by legacy algorithms and by C++20 concept machinery to obtain categories and associated types.
- C++20 concepts such as `std::input_iterator`, `std::forward_iterator`, `std::random_access_iterator`, and `std::contiguous_iterator` check operations and associated types, and they also enforce semantic expectations through their names.
- A legacy iterator tag is a claim, not a proof: declaring `std::random_access_iterator_tag` does not provide `+`, `-`, `[]`, or `<`, and those operations are what algorithms and concepts actually use.
- `std::contiguous_iterator_tag` (C++20) represents contiguous storage; declare it only when elements are truly contiguous and the pointer-like operations support it.
- Prefer `std::iterator_traits<It>` to direct use of nested aliases in generic code, so pointer specializations and custom traits work uniformly.

### Deprecation lifecycle

- `std::iterator` was deprecated in C++17; libstdc++ keeps it as a deprecated declaration, while some standard library implementations may omit deprecated facilities depending on configuration.
- `std::iterator_traits`, iterator tags, and the iterator concepts are the current supported interfaces.
- When updating old code, remove the `std::iterator` base, move its five typedefs into the iterator class body, then compile with `-Wdeprecated-declarations -Werror` to catch any remaining legacy uses.
- Check `iterator_category` and `iterator_concept` together when a type is used by both legacy algorithms and C++20 ranges algorithms.

### Assessment

Review means re-performing these, not re-reading the card.

- [ ] From an empty file, implement the numbered spec in section 2 without looking; compile with `-std=c++20 -Wall -Wextra -Wpedantic -Werror`; output matches `found=4`, `sum=14`, `forward_iterator=yes`.
- [ ] Explain what `std::iterator` is and list the five member typedefs it injected, with their template parameters.
- [ ] Reproduce Trap 1 with `-Werror`; replace the base class with direct typedefs and show the warning disappears.
- [ ] Reproduce Trap 2; explain why inheritance from `std::iterator` does not satisfy `std::forward_iterator`.
- [ ] Reproduce Trap 3; add the missing typedefs and show `std::input_iterator` and `std::iterator_traits` work.
- [ ] Reproduce Trap 4; explain how `iterator_category`, `iterator_concept`, legacy tag dispatch, and C++20 concepts interact.
- [ ] State the difference between `std::iterator` and `std::iterator_traits`; say which one is deprecated and which one is the stable query interface.
- [ ] Given a custom iterator that claims `std::random_access_iterator_tag`, list the missing operations that would prevent `std::random_access_iterator` from accepting it.
- [ ] Rewrite a legacy `struct It : std::iterator<...>` from memory using direct aliases and verify both a legacy algorithm (`std::find`) and a C++20 concept.
- [ ] 10-minute closed-book: implement a minimal forward iterator with direct typedefs, check all five `std::iterator_traits` types with `static_assert`, and explain the C++20 concept result.
