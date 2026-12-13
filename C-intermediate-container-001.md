---
axis: C
scenario: container-selection
syntax: "std::vector / std::array / std::span"
difficulty: intermediate
status: draft
last_reviewed: 2026-12-12
---

# C — Choosing a sequence container

**Axis C — Judge.** Prerequisite: `A-starter-vector-001.md` for `vector` usage. Scope: choosing among `std::vector`, `std::array`, `std::string`, `std::deque`, `std::list`, `std::span`, and `std::string_view`; pass/return conventions; when `vector` is the wrong default. Out of scope: associative-container APIs beyond the key-lookup contrast, allocators, implementation details, and the full API of each container.

## 1. Define

Choose a sequence container from ownership, size flexibility, access/mutation pattern, and interface: `vector` is the default owning dynamic sequence, `array` is fixed-size and inline, `string` is text, `deque` is double-ended, `list` is stable-node, and `span`/`string_view` are non-owning views.

## 2. Implement

Write a program that:

1. defines `sum(std::span<const int>)` to add any contiguous range of `int` values without copying;
2. creates a `std::vector<int>` from `{1, 2, 3}` and a `std::array<int, 3>` from `{4, 5, 6}`;
3. calls `sum` with both containers and asserts the results are 6 and 15;
4. creates a `std::string` containing `"vector"` and a `std::string_view` over it; asserts the size is 6 and the view compares equal to the text;
5. uses `static_assert` to verify the vector, array, and string-view types;
6. prints the text and the combined sum, which should be `vector 21`.

Reference implementation (write your own first):

```bash
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror \
    container_minimal.cpp -o container_minimal
./container_minimal
```

```cpp
// container_minimal.cpp
#include <array>
#include <cassert>
#include <iostream>
#include <span>
#include <string>
#include <string_view>
#include <type_traits>
#include <vector>

int sum(std::span<const int> xs) {
    int total = 0;
    for (int x : xs) total += x;
    return total;
}

int main() {
    std::vector<int> dynamic{1, 2, 3};
    std::array<int, 3> fixed{4, 5, 6};
    std::string text = "vector";
    std::string_view view = text;

    assert(sum(dynamic) == 6);
    assert(sum(fixed) == 15);
    assert(text.size() == 6);
    assert(view == "vector");

    static_assert(std::is_same_v<decltype(dynamic), std::vector<int>>);
    static_assert(std::is_same_v<decltype(fixed), std::array<int, 3>>);
    static_assert(std::is_same_v<decltype(view), std::string_view>);

    std::cout << text << ' ' << sum(dynamic) + sum(fixed) << '\n';
}
```

Expected output:

```text
vector 21
```

The point is not that `span` is always better. The point is that one non-owning function signature covers `vector` and `array`, while `dynamic` and `fixed` still own their elements.

## 3. Recite

### Choose by requirement

| Requirement | Choose | Why |
|---|---|---|
| Runtime-sized owning sequence; default | `std::vector<T>` | Contiguous, amortized growth, cache-friendly |
| Fixed size known at compile time | `std::array<T, N>` | Size is part of the type; no dynamic allocation |
| Text and characters | `std::string` | Owns characters; text operations and C interop |
| Non-owning contiguous ints/objects | `std::span<T>` | Pointer + length; no copy, no ownership |
| Non-owning text | `std::string_view` | No copy, no ownership; valid only while the string lives |
| Push/pop at both ends | `std::deque<T>` | O(1) at both ends; segmented storage |
| Stable iterators/references; splice | `std::list<T>` | Stable nodes; poor locality and no random access |
| Key-based lookup | `std::map`/`std::unordered_map` | Not a sequence container; ordered/average-O(1) lookup |
| C API boundary | `.data()` + `.size()` or `span` | The API speaks pointer + length |

## 4. Traps

### Trap 1 — `vector` for a compile-time fixed size

```cpp
std::array<int, 3> fixed{1, 2, 3};   // size is part of the type
std::vector<int> dynamic(3);          // runtime size; owns a heap buffer
```

**Why:** `array` is the better expression of a fixed, compile-time size and needs no dynamic allocation; use `vector` when the size is a runtime property or must grow. This is a design trap, not a crash.

### Trap 2 — passing by value when you mean "read-only"

```cpp
int sum_copy(std::vector<int> xs);              // copies every element
int sum_ref(const std::vector<int>& xs);        // no copy
int sum_span(std::span<const int> xs);          // no copy, any contiguous ints
```

**Why:** by-value means "I need an independent copy or I intend to sink it"; `const&` means "read this concrete type"; `span<const T>` means "read any contiguous sequence" without taking ownership.

### Trap 3 — returning a view to a local temporary

Complete file:

```cpp
#include <iostream>
#include <span>
#include <vector>

std::span<const int> bad() {
    std::vector<int> v{1, 2, 3};
    return v;          // span to a destroyed vector
}

int main() {
    auto xs = bad();
    std::cout << xs[0] << '\n';
}
```

```bash
g++ -std=c++20 -g -fsanitize=address -fno-omit-frame-pointer \
    container_span.cpp -o container_span
./container_span
```

ASan reports a heap-use-after-free.

**Why:** `span` is a pointer plus a length, not an owner; return the `vector` itself (by value) or ensure the owner outlives the span. The same rule applies to `string_view` returned from a local `string`.

### Trap 4 — choosing `list` just because it is a linked list

```cpp
std::list<int> xs{1, 2, 3};
int total = 0;
for (int x : xs) total += x;   // pointer chasing, cache-unfriendly
```

**Why:** `list` wins when you need stable iterators/references or `splice`; it loses on traversal and random access. `vector` is usually faster for ordinary iteration and should be the default until a measured requirement says otherwise.

### Trap 5 — scanning a vector for a key

```cpp
std::vector<std::pair<int, std::string>> rows; // linear search
std::map<int, std::string> by_id;              // keyed lookup
```

**Why:** `map`/`unordered_map` are not sequence containers; choose them when the access pattern is key-based, not positional. A vector scan is linear and loses as the table grows.

### Trap 6 — C arrays at an internal boundary

```cpp
void c_api(const int* p, std::size_t n);   // required by a C API
std::array<int, 3> a{1, 2, 3};
c_api(a.data(), a.size());
```

**Why:** use `array`/`span` inside C++ and pass pointer + length only at the C API boundary; a raw array does not carry its size and decays to a pointer.

## 5. Misc

### Default and ownership

- Start with `std::vector` unless a specific requirement contradicts it; choose `list`/`deque` only for a concrete reason, not by name.
- `vector`, `array`, `string`, `deque`, and `list` own their elements. `span` and `string_view` do not.
- `std::array` owns its elements inline; it has no dynamic allocation of its own.
- A view must never outlive its owner. Do not return a `span`/`string_view` to a local or temporary.
- `vector<bool>` is a packed proxy specialization, not a general bool container; use `std::vector<char>` for byte elements or `std::bitset` for fixed-size bits.

### Pass and return

- Read-only concrete `vector<T>`: `const std::vector<T>&`.
- Mutating `vector<T>`: `std::vector<T>&`.
- Need an independent copy or intend to sink: pass by value.
- Read-only generic contiguous data: `std::span<const T>`.
- Mutating generic contiguous data: `std::span<T>`.
- Read-only text: `std::string_view`.
- Return owning containers by value; return a view only when the owner provably outlives the view.

### When `vector` is the wrong default

- Fixed compile-time size: `array`.
- Text: `string`.
- Both-end insertion/removal: `deque`.
- Stable iterators/references or splice: `list`.
- Key lookup: `map`/`unordered_map`.
- Non-owning view: `span`/`string_view`.
- C API boundary: pointer + length, with `array`/`span` at the C++ side.

### Assessment

Review means re-performing these, not re-reading the card.

- [ ] From an empty file, implement the numbered spec in section 2 without looking; compile with `-std=c++20 -Wall -Wextra -Wpedantic -Werror`; output matches `vector 21`.
- [ ] Given six scenarios, choose among `vector`, `array`, `string`, `deque`, `list`, `span`, and `map`; justify each with one rule from the table.
- [ ] Explain which types own their elements and which are non-owning views; state the lifetime rule for views.
- [ ] Reproduce Trap 2 and explain the difference between by-value, `const&`, and `std::span<const T>`.
- [ ] Reproduce Trap 3 under ASan; fix it by returning the owner or ensuring the owner outlives the span.
- [ ] Explain when `list` or `deque` beats `vector`, and when `vector` wins despite the asymptotic complexity of the alternative.
- [ ] Rewrite `int sum(const std::vector<int>&)` as `int sum(std::span<const int>)`; state what new callers it accepts and what it gives up.
- [ ] State three cases where `std::span` or `std::string_view` is the wrong tool.
- [ ] Decide between `std::string` and `std::vector<char>` for three text/byte scenarios.
- [ ] 10-minute closed-book: implement `sum(std::span<const int>)` and call it with both a `vector` and an `array`.
