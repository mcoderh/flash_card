---
axis: A
scenario: fixed-size-array
syntax: std::array
difficulty: starter
status: draft
last_reviewed: 2026-12-13
---

# A — `std::array` (fixed-size sequence)

**Axis A — Build.** Scope: `std::array<int, N>` as a fixed-size contiguous sequence — aggregate initialization, `size`/`empty`/`max_size`, `operator[]`/`.at()`/`front`/`back`/`data`, range-for/iterators, `fill`, copy/move, comparison, and `std::get`. Container choice is covered by `C-intermediate-container-001.md`; implementation internals are covered by `B-intermediate-array-002.md`. Out of scope: C arrays, `std::span`, `std::to_array`, `std::array<T, 0>` edge cases, allocators, and template internals.

## 1. Define

`std::array<T, N>` is a fixed-size contiguous sequence that owns exactly `N` elements inline; `N` is part of the type, there is no dynamic allocation, and there is no resize operation.

## 2. Implement

Write a program that:

1. creates `std::array<int, 3> a{1, 2, 3}` and confirms its size;
2. reads elements with `operator[]`, `.at()`, `.front()`, `.back()`, and checks `data() == &a[0]`;
3. sums all elements with a range-for;
4. calls `fill(7)` and confirms every element changed;
5. copies the array, modifies the copy, and confirms the original is unchanged;
6. uses `static_assert` to verify the type and the compile-time size;
7. prints the size, the earlier sum, and the filled value.

Reference implementation (write your own first):

```bash
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror \
    -fsanitize=address,undefined array_minimal.cpp -o array_minimal
./array_minimal
```

```cpp
// array_minimal.cpp
#include <array>
#include <cassert>
#include <iostream>
#include <tuple>
#include <type_traits>

int main() {
    std::array<int, 3> a{1, 2, 3};
    assert(a.size() == 3);
    assert(a[0] == 1);
    assert(a.at(2) == 3);
    assert(a.front() == 1);
    assert(a.back() == 3);
    assert(a.data() == &a[0]);

    int sum = 0;
    for (int x : a) sum += x;
    assert(sum == 6);

    a.fill(7);
    assert(a[0] == 7 && a[1] == 7 && a[2] == 7);

    auto b = a;
    b[0] = 9;
    assert(a[0] == 7);
    assert(b[0] == 9);

    static_assert(std::is_same_v<decltype(a), std::array<int, 3>>);
    static_assert(std::tuple_size_v<decltype(a)> == 3);

    std::cout << "size=" << a.size() << " sum=" << sum << " fill=" << a[0] << '\n';
}
```

Expected output:

```text
size=3 sum=6 fill=7
```

## 3. Recite

This is the complete member/non-member map for `std::array<T, N>`. The whole type and its members are C++11; only later additions are marked with a superscript.

| Group | API | Core | Note |
|---|---|---|---|
| Types | `value_type`, `size_type`, `difference_type` | ✓ | element/size/difference types |
| | `reference`, `const_reference`, `pointer`, `const_pointer` | later | reference/pointer aliases |
| | `iterator`, `const_iterator`, `reverse_iterator`, `const_reverse_iterator` | later | iterator types |
| Construct | `std::array<int, 3> a{};` | ✓ | value-initialized elements (`0` for `int`) |
| | `std::array<int, 3> a{1, 2, 3};` | ✓ | aggregate initialization |
| | `auto b = a;` | ✓ | copy: all `N` elements |
| | `b = a;` | ✓ | copy assignment: all `N` elements |
| | `std::array a{1, 2, 3};`¹⁷ | later | CTAD |
| Size | `a.size()` / `a.empty()` | ✓ | always `N`; `empty()` is `N == 0` |
| | `a.max_size()` | later | also `N` |
| Access | `a[i]` / `a.at(i)` | ✓ | unchecked / checked |
| | `a.front()` / `a.back()` | ✓ | requires `N > 0` |
| | `a.data()` | ✓ | pointer to `N` contiguous elements |
| Iterate | `a.begin()` / `a.end()` | ✓ | half-open range; range-for preferred |
| | `a.cbegin()` / `a.cend()` | later | const iteration |
| | `a.rbegin()` / `a.rend()` / `a.crbegin()` / `a.crend()` | later | reverse iteration |
| Operations | `a.fill(x)` | ✓ | assign `x` to every element |
| | `a.swap(b)` | later | swap all elements |
| Non-member | `std::get<I>(a)` | later | compile-time index |
| | `std::tuple_size<decltype(a)>` / `std::tuple_element<I, decltype(a)>` | later | compile-time traits |
| | structured binding `auto [x, y, z] = a;`¹⁷ | later | aggregate decomposition |
| Compare | `==`, `!=`, `<`, `<=`, `>`, `>=` | later | lexicographical comparison |
| | `<=>`²⁰ | later | three-way comparison |
| Non-member | `std::swap(a, b)` | later | same effect as member `swap` |
| | `std::to_array(c_array)`²⁰ | later | make an array from a C array |

**Not members:** `push_back`, `pop_back`, `insert`, `erase`, `clear`, `resize`, `capacity`, `reserve`, and `shrink_to_fit` do not exist; `std::array` cannot change size.

## 4. Traps

### Trap 1 — default-initialized elements are not zeroed

```cpp
std::array<int, 3> a;     // elements uninitialized
std::array<int, 3> b{};   // elements value-initialized to 0
```

**Why:** `std::array` is an aggregate; `a` default-initializes its elements, while `b{}` value-initializes them. Use `{}` when you need a known starting state.

### Trap 2 — the size is compile-time, and there is no resize

```cpp
int n = 3;
std::array<int, n> a;      // error: n is not a constant expression

std::array<int, 3> b{};
b.push_back(4);            // error: no push_back
```

**Why:** `N` is part of the type and cannot be read from a runtime variable; `std::array` has no dynamic growth. Use `std::vector` when the size changes at runtime.

### Trap 3 — `operator[]` does not check bounds; `.at()` does

```cpp
std::array<int, 3> a{1, 2, 3};
std::cout << a[3] << '\n';      // UB: no bounds check
std::cout << a.at(3) << '\n';   // throws std::out_of_range
```

**Why:** `operator[]` assumes `0 <= i < N`; `.at()` checks and throws. Use `.at()` when the index is not proven valid.

## 5. Misc

- `std::array<T, N>` stores its `N` elements inline; it has no dynamic allocation of its own.
- Use `std::array` when the size is fixed at compile time; use `std::vector` when the size is a runtime property; use a raw array only at a C API boundary.
- Pass read-only arrays by `const std::array<T, N>&`; by value only when you need an independent copy or intend to sink it.
- Copying or moving a `std::array` copies or moves all `N` elements; there is no buffer to steal, so large arrays should usually be passed by reference.
- `a.fill(x)` assigns `x` to every element; `a.swap(b)` swaps all elements.
- `std::get<I>(a)` provides a compile-time index; structured bindings (`auto [x, y, z] = a;`) decompose a fixed-size array.
- `std::array<T, 0>` is valid: `size() == 0`, `empty()` is true, and `begin() == end()`; `front()`/`back()` remain invalid.
- `std::array` is a contiguous range, so it can be viewed by `std::span` without copying.
- `std::to_array` (C++20) creates a `std::array` from a C array when needed.

### Assessment

Review means re-performing these, not re-reading the card.

- [ ] From an empty file, implement the numbered spec in section 2 without looking; compile with `-std=c++20 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined`; output matches `size=3 sum=6 fill=7`.
- [ ] Explain why `std::array<int, 3> a;` is not zeroed while `std::array<int, 3> a{};` is.
- [ ] Show the compile error for a runtime `N` and for `push_back`; explain why both fail.
- [ ] Reproduce Trap 3 and state when `.at()` is preferable to `operator[]`.
- [ ] Given three scenarios, choose `std::array`, `std::vector`, or a C array and justify each choice with one rule.
- [ ] Write `template<std::size_t N> int sum(const std::array<int, N>& a)` from scratch and explain the `const&` and template parameter.
- [ ] Explain the copy/move cost of `std::array` and why passing a large array by value is expensive.
- [ ] Explain `std::get<I>`, `std::tuple_size`, and structured bindings for `std::array`.
- [ ] State the exact type of `a.size()` and why `std::array` can be used with `std::span`.
- [ ] From memory, write one correct use of every API marked **✓** in the table; name the operations that do not exist on `std::array`.
