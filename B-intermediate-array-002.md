---
axis: B
scenario: array-internals
syntax: std::array
difficulty: intermediate
status: draft
last_reviewed: 2026-12-15
---

# B — `std::array` internals

**Axis B — Diagnose.** Prerequisite: `A-starter-array-001.md` and basic aggregate/value-initialization rules. Scope: the libstdc++ implementation of `std::array` — `__array_traits`, the `_M_elems` storage member, zero-size `std::array<T, 0>`, aggregate initialization, pointer iterators, `data()`, tuple/`get`/structured-binding behavior, swap/comparison internals, and the line between standard guarantees and implementation observations. **Out of scope:** writing a replacement container, allocators, `std::span`, ranges algorithms, and the full tuple protocol for non-array types.

## 1. Define

`std::array<T, N>` is an aggregate holding one inline array subobject — in libstdc++, `__array_traits<T, N>::_Type _M_elems`, which is `T[N]` for `N > 0` and a tiny empty helper type for `N == 0` — so it has contiguous fixed-size storage, no allocator, no dynamic allocation, no user-declared constructors or destructor, and contiguous random-access iterators (raw `T*` in libstdc++).

## 2. Implement

Write a program that:

1. creates `std::array<int, 4> a{{1, 2, 3, 4}}` and verifies it is an aggregate;
2. checks `size()`, `std::tuple_size`, `std::tuple_element`, and contiguity through `data() + i == &a[i]`;
3. prints whether `sizeof(std::array<int, 4>)` matches `sizeof(int[4])` as an implementation observation;
4. creates `std::array<int, 0> z{}` and checks `empty()` and `begin() == end()`, printing whether `z.data()` is null as another implementation observation;
5. reads an element through `std::get<1>(a)` and structured bindings, and sums the bound values;
6. copies `a`, mutates one element, and calls `std::swap(a, b)` to verify element-wise copy and swap behavior;
7. creates `std::array<int, 3>` with `std::to_array` (C++20) and verifies its type and contents;
8. prints all observations.

Reference implementation (write your own first):

```bash
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror \
    -fsanitize=address,undefined array_internals.cpp -o array_internals
./array_internals
```

```cpp
// array_internals.cpp
#include <array>
#include <cassert>
#include <cstddef>
#include <iostream>
#include <tuple>
#include <type_traits>
#include <utility>

int main() {
    std::array<int, 4> a{{1, 2, 3, 4}};
    static_assert(std::is_aggregate_v<decltype(a)>);
    static_assert(std::tuple_size_v<decltype(a)> == 4);
    static_assert(std::is_same_v<std::tuple_element_t<1, decltype(a)>, int>);

    assert(a.size() == 4);
    assert(a.data() == &a[0]);
    for (std::size_t i = 0; i < a.size(); ++i) {
        assert(a.data() + i == &a[i]);
    }

    const bool layout_same = sizeof(a) == sizeof(int[4]);
    std::cout << "size=" << a.size() << '\n';
    std::cout << "contiguous=yes\n";
    std::cout << "layout_same_as_c_array=" << (layout_same ? "yes" : "no") << '\n';

    std::array<int, 0> z{};
    assert(z.empty());
    assert(z.begin() == z.end());
    const bool zero_data_null = (z.data() == nullptr);
    std::cout << "zero_size=" << z.size() << '\n';
    std::cout << "zero_data_is_null=" << (zero_data_null ? "yes" : "no") << '\n';

    assert(std::get<1>(a) == 2);
    auto [x0, x1, x2, x3] = a;
    assert(x0 + x1 + x2 + x3 == 10);
    std::cout << "structured_sum=" << x0 + x1 + x2 + x3 << '\n';

    auto b = a;
    b[0] = 99;
    assert(a[0] == 1 && b[0] == 99);
    std::swap(a, b);
    assert(a[0] == 99 && b[0] == 1);
    std::cout << "copy_and_swap=yes\n";

    std::array<int, 3> c = std::to_array({5, 6, 7});
    static_assert(std::is_same_v<decltype(c), std::array<int, 3>>);
    assert(c[0] == 5 && c[2] == 7);
    std::cout << "to_array_size=" << c.size() << '\n';
}
```

Expected output (GCC 15.2, libstdc++):

```text
size=4
contiguous=yes
layout_same_as_c_array=yes
zero_size=0
zero_data_is_null=yes
structured_sum=10
copy_and_swap=yes
to_array_size=3
```

`layout_same_as_c_array` and `zero_data_is_null` are observations of libstdc++'s layout, not portable contracts. The guaranteed part is that `a` is contiguous, has size 4, supports aggregate initialization, exposes the tuple protocol, and copies/swaps its four elements.

## 3. Recite

### libstdc++ layout

```text
std::array<T, N>
└── __array_traits<T, N>::_Type _M_elems
    ├── N > 0 : T[N]                         // plain fixed array, no heap buffer
    └── N == 0: __array_traits<T, 0>::_Type  // empty helper type
                ├── operator T*() -> nullptr
                └── operator[](size_t) -> __builtin_trap()
```

The `array` class has no explicit constructors, copy operations, or destructor; the comment in libstdc++ says “No explicit construct/copy/destroy for aggregate type.” Its special members are implicit and follow the element type `T`.

### Standard guarantees vs implementation observations

| Property | Guarantee or observation |
|---|---|
| Inline storage, no dynamic allocation, no allocator | Guaranteed: elements are owned by the `array` object |
| `size() == N`, `max_size() == N`, `empty() == (N == 0)` | Guaranteed; size is part of the type |
| Contiguity: `data() + i == &a[i]`, `&a[0]` | Guaranteed for valid indices; `[data(), data() + size())` is a valid range |
| Iterator category and contiguity | Guaranteed contiguous random-access iterator; exact type is implementation-defined |
| `iterator` is `T*` | Libstdc++ observation: `using iterator = value_type*` |
| `sizeof(array<T, N>)` | Implementation-specific; libstdc++ has only `_M_elems`, so for `N > 0` it matches `sizeof(T[N])` |
| `sizeof(array<T, 0>)` | Libstdc++ uses an empty helper struct, so the object still has nonzero size |
| `array<T, 0>::data()` is null | Libstdc++ observation: the helper converts to `nullptr`; the standard only requires a valid empty range |
| Aggregate / no user-declared special members | Guaranteed aggregate; libstdc++ declares none |
| Default-initialization `std::array<int, 3> a;` | Elements are default-initialized; scalar elements are indeterminate |
| Value-initialization `std::array<int, 3> a{};` | Elements are value-initialized; scalar elements become zero |
| `swap` complexity | Always O(N): it swaps elements, not a pointer |
| `swap` is `noexcept` conditionally | Libstdc++ uses `__array_traits<T, N>::_Is_nothrow_swappable::value`, an alias of `__is_nothrow_swappable<T>` |
| `<=>` fast path | Libstdc++ may use `__builtin_memcmp` when `T` is memcmp-ordered and not constant-evaluated |

### libstdc++ member map

| API or helper | Libstdc++ implementation |
|---|---|
| `_M_elems` | `__array_traits<T, N>::_Type`; storage for all elements |
| `data()` | `static_cast<pointer>(_M_elems)` |
| `begin()` / `end()` | `data()` and `data() + N` |
| `operator[]` | `_M_elems[n]`, with optional debug subscript check |
| `at(n)` | Checks `n >= N`, then throws `std::out_of_range` via `__throw_out_of_range_fmt` |
| `front()` / `back()` | `_M_elems[0]` / `_M_elems[N - 1]`; undefined when empty |
| `fill(u)` | `std::fill_n(begin(), size(), u)` |
| `swap(other)` | `std::swap_ranges(begin(), end(), other.begin())` |
| `get<I>(a)` | `static_assert(I < N)`, then returns `_M_elems[I]` with value-category preservation |
| `tuple_size<array<T, N>>` | Derives from `integral_constant<size_t, N>` |
| `tuple_element<I, array<T, N>>` | `static_assert(I < N)`, then `using type = T` |
| `operator==` | `std::__equal_aux1` over the two ranges |
| `operator<=>` | `__builtin_memcmp` fast path or element-wise `__synth3way` |
| `to_array` (C++20) | Copies/moves a C array into a new `array`; `memcpy` fast path for trivially copyable types |
| CTAD | Deduction guide deduces `array<T, N>` when all arguments have the same type `T` |

### Reading order in `<array>`

1. `__array_traits<T, N>` and its `N == 0` specialization — the storage abstraction.
2. `struct array` typedefs and `_M_elems` — the object layout.
3. Iterators, capacity, and element access — `data()`/`begin()`/`end()` and bounds checks.
4. Comparisons, `swap`, `get`, and `to_array` — algorithms built on the range.
5. `tuple_size`/`tuple_element` and `__is_tuple_like_impl` — why structured bindings work.

## 4. Traps

Each snippet is a fragment unless marked complete: wrap it in a function and add the headers it uses. Do not just read these; compile them and observe.

### Trap 1 — `std::array<T, 0>` is a real object with a special empty helper

```cpp
std::array<int, 0> z{};
static_assert(sizeof(z) >= 1);       // every C++ object has nonzero size
assert(z.empty());
assert(z.begin() == z.end());
std::cout << "data_null=" << (z.data() == nullptr) << '\n';  // libstdc++: yes

// z[0];   // UB: libstdc++ __array_traits<T, 0>::_Type::operator[] calls __builtin_trap()
```

**Why:** libstdc++ cannot store `T[0]`, so `__array_traits<T, 0>::_Type` is an empty struct whose conversion to `T*` returns `nullptr` and whose `operator[]` traps. The empty struct still occupies one byte, and `data() == nullptr` is an implementation observation, not a portable contract. Only the empty range `[begin(), end())` and `size() == 0` are guaranteed; never index or dereference `data()`.

### Trap 2 — default initialization leaves scalar elements indeterminate

```cpp
struct S { int x; };

std::array<int, 3> a;        // elements indeterminate
std::array<int, 3> b{};      // elements are zero
std::array<S, 2> s;          // s[0].x and s[1].x indeterminate
std::array<S, 2> t{};        // S{} value-init -> x is zero
```

**Why:** `std::array` is an aggregate with implicit special members; default-initialization does not initialize its elements beyond what default-initialization of `T` does. For scalar types that leaves indeterminate values, and reading them is undefined behavior. Use `{}` when you want value-initialization, and prefer `std::array<int, 3> a{};` for zeroed arrays.

### Trap 3 — `std::array` is an object, not a decaying pointer

```cpp
void consume(const int* p, std::size_t n);

std::array<int, 3> a{1, 2, 3};
// consume(a, a.size());   // error: std::array does not decay to int*
consume(a.data(), a.size());

auto copy = a;             // copies all 3 elements; copy.data() != a.data()
int* p = a.data();         // pointer to the first element
```

**Why:** unlike a built-in array, `std::array` is a class object: its `sizeof` covers all elements (plus possible padding), it does not decay in function arguments, and copy construction copies each element. Pass `const std::array<T, N>&` to avoid copies, or pass `data()` plus `size()` at a C API boundary; do not expect a pointer conversion.

### Trap 4 — swapping arrays swaps elements, not a buffer pointer

```cpp
std::array<std::string, 3> a{"a", "b", "c"};
std::array<std::string, 3> b{"x", "y", "z"};
std::swap(a, b);   // std::swap_ranges over all 3 elements, O(N)
```

**Why:** `std::array` has no separately allocated buffer pointer to exchange. Its `swap` calls `std::swap_ranges(begin(), end(), other.begin())`, so swapping two arrays is O(N), not O(1) like swapping two `std::vector`s. The `noexcept` specification depends on whether `T` is nothrow-swappable, and the free `std::swap` overload is deleted when `T` is not swappable. For large arrays in a hot path, reconsider whether an owning `std::vector` or a pointer-based view is the better design.

### Trap 5 — structured bindings copy by value unless you bind by reference

```cpp
std::array<int, 2> a{1, 2};

auto [x, y] = a;       // copies: x and y are ints
x = 9;                 // a[0] is still 1

auto& [rx, ry] = a;    // aliases: rx and ry refer to a[0] and a[1]
rx = 9;                // a[0] becomes 9

// std::get<i>(a);     // error: template index must be a constant expression
static_assert(std::tuple_size_v<decltype(a)> == 2);
```

**Why:** `std::array` opts into the tuple protocol through `std::get<I>`, `std::tuple_size`, and `std::tuple_element`; `std::get<I>(a)` returns `T&` for a non-const array, but `auto [x, y]` deduces each bound name by value. Use `auto&` or `auto&&` to alias elements. `get<I>` takes a compile-time index and checks `I < N` with `static_assert`; use `a[i]` or `a.at(i)` for runtime indices.

## 5. Misc

### `std::array` vs built-in array

- `std::array` is copyable, assignable, returnable by value, and has `.size()`, `.at()`, `.data()`, and member `swap`; a built-in array is not copy-assignable and decays in many expressions.
- Both store elements inline and contiguously, but `std::array` does not decay to a pointer; use `.data()` at C API boundaries.
- `std::array<T, 0>` is valid; a built-in `T[0]` is not standard C++. Empty arrays still have nonzero object size.
- `std::array` is an aggregate and supports structured bindings through the tuple protocol; raw arrays do not have `.size()` or `std::get`.

### Reading and using the implementation

- The only data member in libstdc++ is `_M_elems`; `data()` casts it to `pointer`, and all element access goes through it. Do not depend on the member name or exact layout in portable code.
- `operator[]` does not bounds-check in the standard; `.at()` throws `std::out_of_range`. Libstdc++'s `__glibcxx_requires_subscript` debug hook is not a standard safety guarantee.
- `front()` and `back()` are undefined on an empty array; `fill()` on an empty array is a no-op.
- `std::array` is a structural type when `T` is structural, so it can be a non-type template parameter in C++20; this follows from being an aggregate with public data.
- Because elements are inline, moving a `std::array` moves each element; it cannot steal a buffer. Use `std::vector` when runtime size or O(1) move/swap is required.
- `std::to_array` returns an owning `std::array` copy (or move when passed an rvalue); it is not a non-owning view — use `std::span` for that.
- Libstdc++'s `<=>` and `to_array` have `memcmp`/`memcpy` fast paths for suitable trivially copyable or memcmp-ordered types; they are optimizations, not semantic differences from element-wise comparison or copy.
- Constexpr support has grown across standards: C++17 made `begin`/`end`/`data` constexpr; C++20 made more operations constexpr and added `to_array`. Check the feature-test macros for cross-version code.

### Source map

The print-ready annotated source is `output/array.print.html` / `.pdf` (portrait) and `output/array.print.landscape.html` / `.pdf` (landscape, two columns, 7pt). The source snapshot is `docs/source/array`.

### Assessment

Review means re-performing these, not re-reading the card.

- [ ] From an empty file, implement the numbered spec in section 2 without looking; compile with `-std=c++20 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined`; output matches the eight lines in section 2.
- [ ] Draw the libstdc++ `std::array<T, N>` layout from memory, including `__array_traits<T, N>` and the `N == 0` specialization.
- [ ] State five `std::array` properties guaranteed by the standard and three observations that are libstdc++-specific; no code may rely on the observations.
- [ ] Reproduce Trap 1; explain how libstdc++ represents `std::array<T, 0>` and why `data() == nullptr` is not portable.
- [ ] Reproduce Trap 2 with an uninitialized `std::array<int, 3>` and with `std::array<S, 2>`; fix both with value-initialization.
- [ ] Reproduce Trap 3; show that passing `std::array` to a `int*` function does not compile and fix it with `data()`/`size()` or a reference.
- [ ] Reproduce Trap 4; explain why `std::swap` on a `std::array` is O(N) and when it is declared `noexcept` or deleted.
- [ ] Reproduce Trap 5; show the difference between `auto`, `auto&`, and `auto&&` structured bindings and explain why `std::get<I>` requires a compile-time index.
- [ ] Read `docs/source/array` from `__array_traits` to the tuple protocol; identify where `at()`, `get<I>`, `swap`, and `to_array` are implemented.
- [ ] 10-minute closed-book: implement a small `std::array`-like aggregate with `T[N]` storage, `size()`, `data()`, `begin()`/`end()`, and `operator[]`, and explain why its swap is O(N).
