---
axis: A
scenario: dynamic-array
syntax: std::vector
difficulty: starter
status: draft
last_reviewed: 2026-12-12
---

# A — `std::vector` (owning dynamic array)

**Axis A — Build.** Scope: `std::vector<int>` as an owning sequence — construction, `size`/`empty`, `capacity`/`reserve`, `push_back`/`pop_back`, `resize`/`clear`, `operator[]`/`.at()`/`front`/`back`/`data`, range-for/`begin`/`end`, and copy/move. Container choice among STL types is a separate card: `C-intermediate-container-001.md`. Out of scope: `insert`/`erase`, reverse iterators, `emplace_back`, growth-factor details, and template internals. Brief answers for physical-card prompts cover `size() - 1`, `vector<bool>`, allocators, exception safety, ABI/layout, and debug tooling.

## 1. Define

`std::vector<T>` is a contiguous, dynamically sized sequence that owns its elements: it keeps `size()` live elements in a block with room for `capacity()` elements, grows by allocating a larger block and moving the elements into it when needed, and destroys the elements and frees the block in its destructor.

## 2. Implement

Write a program that:

1. creates an empty `std::vector<int>` and confirms `empty()` and `size() == 0`;
2. creates a second vector from `{4, 5, 6}` and confirms its size and last element;
3. appends `10`, `20`, `30` to the first vector, confirms the size, reads the first and last elements, and sums all elements with a range-for;
4. overwrites the middle element with `21`;
5. reserves capacity for 10 elements, confirms `capacity() >= 10` while `size()` is still 3;
6. clears the vector, confirms it is empty, and confirms capacity was not reduced;
7. uses `static_assert` to verify the element type, the size type, and the reference type returned by `operator[]` and `.at()`;
8. prints the final size and emptiness.

Reference implementation (write your own first):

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

## 3. Recite

This is the complete member/non-member map for `std::vector<T>`; the **Core** column marks the starter subset. Anything marked **later** is deliberately deferred.

| Group | API | Core | Note |
|---|---|---|---|
| Types | `value_type`, `size_type` | ✓ | element and size types used in signatures |
| | `reference`, `const_reference`, `pointer`, `const_pointer`, `difference_type`, `allocator_type` | later | reference/pointer/iterator plumbing |
| | `iterator`, `const_iterator`, `reverse_iterator`, `const_reverse_iterator` | later | iterator types |
| Construct | `vector()` | ✓ | empty |
| | `vector(n)` | ✓ | `n` value-initialized elements (`0` for `int`) |
| | `vector(n, x)` | ✓ | `n` copies of `x` |
| | `vector{1, 2, 3}`¹¹ | ✓ | initializer-list construction |
| | `vector(first, last)` | later | copy a range |
| | `vector(const vector&)` / `vector(vector&&)`¹¹ | ✓ | copy is O(n); move is cheap |
| | allocator-aware constructors¹¹ | later | allocator-extended copy/move; basic allocator args are C++98 |
| Assign | `operator=(const vector&)` / `operator=(vector&&)`¹¹ | ✓ | copy/move replacement |
| | `operator=(initializer_list)`¹¹ | later | replace contents from a list |
| | `assign(n, x)` / `assign(first, last)` / `assign(ilist)`¹¹ | later | replace all contents |
| | `get_allocator()` | later | allocator access |
| Access | `at(i)` | ✓ | checked; throws `std::out_of_range` |
| | `v[i]` | ✓ | unchecked |
| | `front()` / `back()` | ✓ | requires a non-empty vector |
| | `data()` | ✓ | pointer to `size()` contiguous elements |
| Iterate | `begin()` / `end()` | ✓ | half-open range; range-for preferred |
| | `cbegin()` / `cend()`¹¹ | later | const iteration |
| | `rbegin()` / `rend()` / `crbegin()` / `crend()`¹¹ | later | `rbegin`/`rend` are C++98; `crbegin`/`crend` are C++11 |
| Capacity | `empty()` / `size()` | ✓ | live elements; `size_type` is unsigned |
| | `capacity()` / `reserve(n)` | ✓ | `reserve` changes capacity, not size |
| | `max_size()` | later | implementation limit |
| | `shrink_to_fit()`¹¹ | ✓ | non-binding request to reduce capacity |
| Modify | `push_back(x)` | ✓ | append; may reallocate |
| | `pop_back()` | ✓ | requires a non-empty vector |
| | `resize(n)` / `resize(n, x)` | ✓ | change size; value-initialize or copy |
| | `clear()` | ✓ | size 0; keeps capacity |
| | `insert(pos, value)` / `insert(pos, count, value)` | later | shifts elements; invalidation rules |
| | `insert(pos, first, last)` / `insert(pos, ilist)`¹¹ | later | range insertion; returns iterator since C++11 |
| | `emplace(pos, args...)`¹¹ | later | construct in place; returns iterator since C++17 |
| | `erase(pos)` / `erase(first, last)` | later | shifts elements; returns iterator since C++11 |
| | `emplace_back(args...)`¹¹ | later | construct in place; returns reference since C++17 |
| | `swap(other)` | later | O(1) buffer swap |
| Compare | `==`, `!=`, `<`, `<=`, `>`, `>=` | later | lexicographical comparison |
| | `<=>`²⁰ | later | three-way comparison |
| Non-member | `std::swap(a, b)` | later | same effect as member `swap` |
| | `std::erase(v, x)` / `std::erase_if(v, pred)`²⁰ | later | erase helpers |

**Superscripts** mark the standard that introduced the form: ¹¹ = C++11, ²⁰ = C++20. Unmarked forms are C++98/03. Signature-only changes (return types) are noted in the Note column.

**Not members:** `sort`, `find`, and `lower_bound` live in `<algorithm>` (or `std::ranges` later). **Not this table:** `vector<bool>` is a packed proxy specialization, not a normal `vector<T>`.

## 4. Traps

Each snippet is a fragment unless marked complete. Compile the complete ones and observe the failure; do not just read the explanation.

### Trap 1 — accessing an empty vector

```cpp
std::vector<int> v;
std::cout << v.front() << '\n';   // UB: v is empty
v.pop_back();                     // UB: v is empty
```

Correct pattern:

```cpp
if (!v.empty()) {
    std::cout << v.front() << ' ' << v.back() << '\n';
    v.pop_back();
}
```

**Why:** `front()`, `back()`, and `pop_back()` require `!empty()`; violating that precondition is undefined behavior. Guard the operation with `empty()` or prove the vector is non-empty.

### Trap 2 — copying a vector copies every element

```cpp
std::vector<int> v{1, 2, 3};
std::vector<int> w = v;   // deep copy: O(n)
w[0] = 99;
assert(v[0] == 1);        // original unchanged
assert(w[0] == 99);
```

**Why:** `std::vector` has value semantics; its copy constructor allocates a new buffer and copies every element. Passing a vector by value does the same thing; the parameter-passing rules are in `C-intermediate-container-001.md`.

### Trap 3 — `vector<bool>` is a proxy specialization

```cpp
std::vector<bool> bits{true, false};
// bool& r = bits[0];                  // error: proxy, not bool&
std::vector<bool>::reference x = bits[0];
x = false;                              // writes through
bool value = bits[0];                   // real bool copy
assert(bits[0] == false);
assert(value == false);
```

**Why:** `vector<bool>` packs bits; `operator[]` returns a proxy class, not `bool&`. Use `bool` when you need a value, `std::vector<char>` for byte elements, or `std::bitset` for fixed-size bits.

## 5. Terminologies

| Term | Meaning |
|---|---|
| Sequence container | An STL container whose elements are ordered and accessible by position (`vector`, `array`, `deque`, `list`). |
| Contiguous storage | Elements occupy adjacent memory, so `data() + i == &v[i]` for valid `i`. |
| `size` vs `capacity` | `size()` is the number of live elements; `capacity()` is how many elements the current allocation can hold. |
| Value-initialized | Initialized as if by `T{}`; for `int` this means `0`. `vector(n)` value-initializes its `n` elements for scalar types. |
| Reallocation | Allocating a larger buffer, moving/copying the elements, and freeing the old buffer. |
| Amortized O(1) | Constant average cost per `push_back` over a sequence of pushes, even though an occasional reallocation is O(n). |
| Iterator | A generalized pointer into a container; `begin()`/`end()` form a half-open range. |
| Invalidation | A reference, pointer, or iterator that no longer refers to a valid element after a mutation or reallocation. |
| `size_type` | The unsigned type returned by `size()`; subtracting from 0 can wrap. |
| Proxy reference | A class that behaves like a reference but is not one, such as `std::vector<bool>::reference`. |
| Allocator | The policy object used to allocate and deallocate storage; the default is `std::allocator<T>`. |
| Strong exception guarantee | If an operation throws, the container is left unchanged. |
| `move_if_noexcept` | Reallocation policy: move when the move constructor is `noexcept` or copying is unavailable; otherwise copy. |
| ABI / object layout | The binary layout and `sizeof` of a type; implementation-defined and not portable. |
| Non-owning view | A pointer-plus-length view such as `std::span`; it does not own or extend the storage. |

## 6. Misc

Container choice is a separate card: `C-intermediate-container-001.md`; implementation traps are in `B-advanced-vector-002.md`. The rules below are specific to using `vector` once you have chosen it.

### Access and traverse

- `v[i]` is unchecked; use it only when you have proven `0 <= i < v.size()`. Otherwise `v.at(i)` checks and throws `std::out_of_range`.
- Check `!v.empty()` before `v.front()`, `v.back()`, or any `size() - 1` arithmetic.
- Prefer range-for for whole-container traversal: `for (const int& x : v)` to read without copies; `for (int& x : v)` to mutate.
- Use an index loop only when you need the index or a non-default step. For a reverse loop, use `std::ssize(v)` or reverse iterators, not `v.size() - 1` on an unchecked vector.

### Size, capacity, and lifetime

- `size()` is the number of live elements; `capacity()` is how many could fit before reallocation. Only indices below `size()` are valid.
- `reserve(n)` changes capacity, not size; use it before a known number of `push_back` calls to avoid repeated reallocations.
- `resize(n)` changes `size()`: it appends value-initialized elements (`0` for `int`) or copies of a supplied value, and destroys elements when shrinking. `reserve(n)` only changes capacity.
- `clear()` destroys all elements and leaves capacity unchanged; `shrink_to_fit()` is a non-binding request to reduce capacity.
- Copying is O(n); moving is cheap and leaves the source valid but unspecified (usually empty). Do not keep using a moved-from vector except to assign, clear, or destroy it.
- Do not keep a reference or pointer to an element across `push_back`, `reserve`, or `resize`: the buffer may move. This is iterator invalidation; treat it as an advanced topic for now.

### Physical-card extras

- **`size() - 1`:** `size()` returns an unsigned `size_type`; on an empty vector, `v.size() - 1` wraps to the largest value. Check `!v.empty()`, use `std::ssize(v)` (C++20), or write `i + 1 < v.size()`.
- **Allocators:** `vector` allocates through its allocator (`std::allocator<T>` by default). Stateful allocator propagation is advanced; do not assume a custom allocator behaves like `std::allocator`.
- **Exception safety:** `push_back` and `reserve` provide the strong guarantee except when a non-CopyInsertable `T` has a throwing move constructor. Reallocation uses `move_if_noexcept` to choose copy vs move.
- **ABI/layout:** `sizeof(vector)` and the object layout are implementation-defined; do not `memcpy`, `memset`, or reinterpret a vector.
- **Debug tooling:** ASan/UBSan and debug-mode library assertions can catch some invalid accesses; they are tooling, not language guarantees.

### Assessment

Review means re-performing these, not re-reading the card.

- [ ] From an empty file, implement the numbered spec in section 2 without looking; predict every assertion and the output; compile with `-std=c++20 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined`; all assertions pass and the output matches.
- [ ] Explain the difference between `size()` and `capacity()`, and state exactly what `reserve(10)`, `clear()`, and `shrink_to_fit()` do to each.
- [ ] Reproduce Trap 1: call `front()`, `back()`, or `pop_back()` on an empty vector on paper; explain the undefined behavior and show the `!empty()` guard.
- [ ] Reproduce Trap 2 and explain why `w[0] = 99` does not change `v`, and why passing a vector by value is expensive.
- [ ] Reproduce Trap 3; explain why `bool&` fails, what the proxy does on assignment, and when to use `vector<char>` or `bitset` instead.
- [ ] State the precondition for `v[i]` and what `.at(i)` does when it fails; the ASan bounds demonstration is in `B-advanced-vector-002.md`.
- [ ] State one case where `vector` is the wrong container and name the alternative; the full decision table lives in `C-intermediate-container-001.md`.
- [ ] In a real program, find an unchecked `v[i]` whose index is not proven valid; replace it with `.at(i)` or add the proof.
- [ ] State the exact type of `v.size()` and why it is unsigned; the `size() - 1` underflow trap is in `B-advanced-vector-002.md`.
- [ ] 10-minute closed-book exercise: read integers into a vector, print their sum, minimum, and maximum, and handle empty input without reading `v[0]`.
- [ ] From memory, write one correct use of every API marked **✓** in the table; name the operations marked **later**, explain why they are deferred, and explain the difference between `resize` and `reserve`.
- [ ] Answer every prompt on the physical card from memory; the traps and Miscellaneous extras cover `size() - 1`, `vector<bool>`, allocators, exception safety, ABI/layout, and debug tooling.
