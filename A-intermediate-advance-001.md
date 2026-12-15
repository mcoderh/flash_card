---
axis: A
scenario: iterator-navigation
syntax: std::advance
difficulty: intermediate
status: draft
last_reviewed: 2026-12-15
---

# A — `std::advance`

**Axis A — Build.** Prerequisite: `B-intermediate-iterator-001.md` for iterator categories and `std::iterator_traits`. Scope: `std::advance(it, n)` semantics, iterator-category dispatch, return type, complexity, negative offsets, bounds and invalidation rules, and comparison with `std::next`, `std::prev`, `std::distance`, and C++20 `std::ranges::advance`. **Out of scope:** writing full random-access iterators, stream iterator internals, ranges sentinel design, and container-specific iterator implementations.

## 1. Define

`std::advance(it, n)` advances the iterator `it` in place by `n` positions and returns `void`: it uses `it += n` in constant time for random-access iterators, walks `++it` or `--it` in O(|n|) time for bidirectional iterators (negative `n` allowed), and only walks `++it` in O(n) time for input/forward iterators where `n` must be non-negative; it performs no bounds checking and cannot detect invalidated iterators.

## 2. Implement

Write a program that:

1. implements `my_advance_impl` overloads for `random_access_iterator_tag`, `bidirectional_iterator_tag`, `forward_iterator_tag`, and `input_iterator_tag`, plus a `my_advance` dispatcher using `std::iterator_traits<It>::iterator_category`;
2. advances a `std::vector<int>::iterator` by `+3` and `-2`, and compares the result with `std::advance`;
3. advances a `std::list<int>::iterator` by `+2` and `-1` to exercise the bidirectional overload;
4. advances a `std::forward_list<int>::iterator` by `+2` and a `std::array<int, 3>::iterator` by `+2`;
5. uses `std::next` and `std::prev` to show they return new iterators without modifying the original;
6. checks with `static_assert` that `std::advance` returns `void`;
7. prints the observed values.

Reference implementation (write your own first):

```bash
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror \
    -fsanitize=address,undefined advance_probe.cpp -o advance_probe
./advance_probe
```

```cpp
// advance_probe.cpp
#include <array>
#include <cassert>
#include <forward_list>
#include <iostream>
#include <iterator>
#include <list>
#include <type_traits>
#include <utility>
#include <vector>

template <class It, class Dist>
void my_advance_impl(It& it, Dist n, std::random_access_iterator_tag) {
    it += n;
}

template <class It, class Dist>
void my_advance_impl(It& it, Dist n, std::bidirectional_iterator_tag) {
    if (n >= 0) {
        while (n-- > 0) ++it;
    } else {
        while (n++ < 0) --it;
    }
}

template <class It, class Dist>
void my_advance_impl(It& it, Dist n, std::forward_iterator_tag) {
    assert(n >= 0);
    while (n-- > 0) ++it;
}

template <class It, class Dist>
void my_advance_impl(It& it, Dist n, std::input_iterator_tag) {
    assert(n >= 0);
    while (n-- > 0) ++it;
}

template <class It, class Dist>
void my_advance(It& it, Dist n) {
    using Category = typename std::iterator_traits<It>::iterator_category;
    my_advance_impl(it, n, Category{});
}

int main() {
    std::vector<int> v{10, 20, 30, 40, 50};
    auto vit = v.begin();
    std::advance(vit, 3);
    assert(*vit == 40);
    auto my_vit = v.begin();
    my_advance(my_vit, 3);
    assert(my_vit == vit);
    my_advance(my_vit, -2);
    assert(*my_vit == 20);
    std::cout << "vector_advance=" << *vit << '\n';
    std::cout << "negative_advance=" << *my_vit << '\n';

    std::list<int> l{1, 2, 3, 4};
    auto lit = l.begin();
    std::advance(lit, 2);
    assert(*lit == 3);
    auto my_lit = l.begin();
    my_advance(my_lit, 2);
    assert(my_lit == lit);
    my_advance(my_lit, -1);
    assert(*my_lit == 2);
    std::cout << "list_advance=" << *lit << '\n';

    std::forward_list<int> fl{7, 8, 9, 10};
    auto fit = fl.begin();
    std::advance(fit, 2);
    assert(*fit == 9);
    auto my_fit = fl.begin();
    my_advance(my_fit, 2);
    assert(my_fit == fit);
    std::cout << "forward_list_advance=" << *fit << '\n';

    std::array<int, 3> arr{4, 5, 6};
    auto ait = arr.begin();
    std::advance(ait, 2);
    assert(*ait == 6);
    auto my_ait = arr.begin();
    my_advance(my_ait, 2);
    assert(my_ait == ait);
    std::cout << "array_advance=" << *ait << '\n';

    auto nxt = std::next(v.begin(), 2);
    auto prv = std::prev(v.end(), 2);
    assert(*nxt == 30 && *prv == 40);
    std::cout << "next=" << *nxt << " prev=" << *prv << '\n';

    static_assert(std::is_same_v<
        decltype(std::advance(std::declval<std::vector<int>::iterator&>(), 1)),
        void>);
    std::cout << "advance_returns_void=yes\n";
}
```

Expected output:

```text
vector_advance=40
negative_advance=20
list_advance=3
forward_list_advance=9
array_advance=6
next=30 prev=40
advance_returns_void=yes
```

The tag-dispatched overload is the core implementation idea: adding a new iterator category changes which overload runs; random-access iterators go straight to `+= n`, while forward/bidirectional iterators must step one position at a time.

## 3. Recite

### Signature and semantics

```cpp
template <class InputIt, class Distance>
constexpr void advance(InputIt& it, Distance n); // constexpr since C++17
```

- Modifies `it` by reference; returns `void`.
- `n` is converted to `iterator_traits<InputIt>::difference_type` in libstdc++.
- It does not check bounds, element lifetime, or iterator validity.
- Negative `n` is allowed only for bidirectional and random-access iterators.
- Output iterators are not input iterators; libstdc++ provides a deleted `__advance` overload to diagnose that misuse.

### Cost by iterator category

| Iterator category | Negative `n` | Implementation strategy | Complexity |
|---|---|---|---|
| Input iterator | Not allowed (`n >= 0`) | Repeated `++it` | O(n) |
| Forward iterator | Not allowed (`n >= 0`) | Repeated `++it` | O(n) |
| Bidirectional iterator | Allowed | Repeated `++it` or `--it` | O(abs(n)) |
| Random-access iterator | Allowed | `it += n` (libstdc++ special-cases `+1` and `-1`) | O(1) |
| Output iterator | Not supported | Rejected by the input-iterator requirement / deleted overload | Not valid |

The standard does not require a particular implementation, only the complexity and effects above. The category dispatch shown in section 2 mirrors libstdc++'s `__advance` overloads in `bits/stl_iterator_base_funcs.h`.

### Related algorithms

| Function | Returns | Modifies original? | Notes |
|---|---|---|---|
| `std::advance(it, n)` | `void` | Yes, `it` by reference | Generic; category-dispatched |
| `std::next(it, n = 1)` | Iterator copy | No | C++11; copies `it` then calls `advance` |
| `std::prev(it, n = 1)` | Iterator copy | No | C++11; requires bidirectional iterator; advances by `-n` |
| `std::distance(first, last)` | `difference_type` | No | O(1) for random access, O(n) otherwise |
| `std::ranges::advance(it, n)` | `void` | Yes | C++20; concept-based dispatch; supports input/output iterators |
| `std::ranges::advance(it, bound)` | `void` | Yes | C++20; advances to sentinel `bound` |
| `std::ranges::advance(it, n, bound)` | Remaining distance | Yes | C++20; stops at bound and returns unused count |

### Picking the right operation

- You need to update an existing iterator in place: `std::advance(it, n)`.
- You need a new iterator and want to leave the original unchanged: `std::next(it, n)`.
- You are moving backward from a bidirectional/random-access iterator: `std::prev(it, n)` or `std::advance(it, -n)`.
- You know the iterator is random access and want direct iterator arithmetic: `it += n` / `it -= n`; `std::advance` is for generic code where the category varies.
- You need distances: `std::distance(first, last)`; do not repeatedly advance from `begin()` inside a loop.
- You are in C++20 and may have a sentinel or a C++20-only iterator: `std::ranges::advance`; it uses concepts and supports sentinels.
- You are moving a `std::list` or `std::forward_list` iterator far: remember the cost is linear; if the operation is hot, consider a different data structure or retain an iterator/cursor.

## 4. Traps

Each snippet is a fragment unless marked complete: wrap it in a function and add the headers it uses. Do not just read these; compile them and observe.

### Trap 1 — `std::advance` returns `void`

```cpp
std::vector<int> v{10, 20, 30, 40};

auto it = v.begin();
auto jt = std::advance(it, 2);   // error: cannot initialize 'jt' with void
std::advance(it, 2);             // correct: modifies it in place
assert(*it == 30);

auto kt = std::next(v.begin(), 2); // returns a new iterator; v.begin() unchanged
assert(*kt == 30);
```

**Why:** `std::advance` takes the iterator by non-const reference for in-place modification and returns `void`. Use `std::next` or `std::prev` when you want a returned iterator, or call `std::advance` as a separate statement and then read `it`.

### Trap 2 — negative offsets on forward or input iterators are undefined behavior

```cpp
std::forward_list<int> xs{1, 2, 3};
auto it = xs.begin();

// std::advance(it, -1); // precondition violated: negative count
// std::prev(it);       // does not compile: forward iterator is not bidirectional

std::vector<int> v{1, 2, 3};
auto vit = v.begin();
std::advance(vit, 2);
std::advance(vit, -1);   // OK: vector iterator is random access
assert(*vit == 2);
```

**Why:** input and forward iterators only support `++`, so the precondition for `std::advance` is `n >= 0`; libstdc++ has a debug `__glibcxx_assert(__n >= 0)`, but in release builds a negative signed count in the decrement loop is undefined behavior (and can loop for a long time or wrap). Bidirectional iterators (`std::list`, `std::set`) and random-access iterators (`std::vector`, `std::array`, pointers) support negative offsets; `std::prev` is restricted to bidirectional iterators at compile time.

### Trap 3 — advancing past `end()` or before `begin()` is undefined behavior

```cpp
std::vector<int> v{10, 20, 30};

auto it = v.begin();
std::advance(it, 3);
assert(it == v.end());      // one-past-the-end is valid to hold
// std::advance(it, 1);     // UB: beyond end()
// assert(*it);             // UB: dereferencing end()

auto jt = v.begin();
// std::advance(jt, -1);    // UB: before begin() for a random-access iterator
```

**Why:** `std::advance` only moves the iterator; it never compares against `begin()` or `end()`. A one-past-the-end iterator is valid to hold and compare, but advancing beyond it, decrementing before `begin()`, or dereferencing an end iterator is undefined behavior. Check available distance or ensure callers prove the range; for random-access iterators, compare `n` with `distance(begin, end)` (or `end - it`) before advancing.

### Trap 4 — `std::advance` is O(n) on list and forward_list, not O(1)

```cpp
std::list<int> xs(1000);
for (int i = 0; i < 1000; ++i) {
    auto it = xs.begin();
    std::advance(it, i);   // total O(n^2) over the loop
    // use *it or move an iterator incrementally instead
}
```

**Why:** only random-access iterators implement `it += n` in constant time. `std::list` is bidirectional and `std::forward_list` is forward; each `std::advance` walks node by node in O(abs(n)), so repeatedly advancing from `begin()` to index `i` costs O(n²) across a loop. Keep a moving iterator (`++it`), use a random-access container (`std::vector`) when random indexing is hot, or cache positions.

### Trap 5 — `std::advance` cannot detect an invalidated iterator

Complete file:

```cpp
#include <iostream>
#include <iterator>
#include <vector>

int main() {
    std::vector<int> v{1, 2, 3};
    auto it = v.begin();
    v.push_back(4);          // may reallocate and invalidate it
    std::advance(it, 1);     // moving a stale iterator is UB
    std::cout << *it << '\n';
}
```

```bash
g++ -std=c++20 -g -fsanitize=address,undefined \
    advance_invalidated.cpp -o advance_invalidated
./advance_invalidated
```

ASan reports a **heap-use-after-free** when `*it` is read (and the `std::advance` step already used the stale pointer).

**Why:** `std::advance` is just iterator arithmetic/stepping; it has no knowledge of the container or its reallocation history. Any operation that reallocates or erases invalidates iterators according to that container's rules; reacquire `begin()`/the iterator after mutation or `reserve()` enough capacity before storing it. The same applies to `std::next` and `std::prev` when given a stale iterator copy.

## 5. Misc

### Implementation notes

- Libstdc++ implements `std::advance` in `/usr/include/c++/15/bits/stl_iterator_base_funcs.h`: `advance` converts the distance to `iterator_traits<InputIt>::difference_type`, obtains `std::__iterator_category`, and calls the matching `__advance` overload.
- The random-access overload special-cases compile-time `+1` and `-1` to use `++`/`--`; otherwise it executes `it += n`.
- The bidirectional overload uses `while (n--) ++it` for positive counts and `while (n++) --it` for negative counts.
- The input/forward overload checks `n >= 0` via a debug assertion and loops `++it`.
- The output-iterator overload is deleted in C++11 and later, giving a clearer error than a missing `++` operation.
- `std::next` and `std::prev` are thin wrappers around `advance`; `next` calls `advance(x, n)` and returns `x`, while `prev` calls `advance(x, -n)` and requires bidirectional iterators.

### Correctness and performance rules

- `std::advance` does not return the iterator; use `std::next`/`std::prev` for returned copies.
- For random-access iterators, `it += n` is direct and O(1); use `std::advance` in generic code where the category is not statically known.
- For `std::list`, `std::forward_list`, and other node-based containers, advancing is linear; avoid repeated `advance(begin, i)` in loops.
- Check bounds yourself: `std::advance(it, n)` assumes the final position lies in `[begin(), end()]` (or is valid for the container); `n` negative requires a position not before `begin()` and a bidirectional/random-access iterator.
- Never retain an iterator across a potentially reallocating or erasing operation; `std::advance` cannot refresh a stale iterator.
- `std::advance` works on raw pointers and `std::array` iterators as random-access iterators; `std::advance(p, n)` is equivalent to `p += n`.
- `std::advance` is `constexpr` since C++17 when the iterator operations are constexpr; this allows constexpr traversal in C++17+.
- Use `std::ranges::advance` in C++20 when you need concept-based dispatch, sentinel bounds, or a remaining-distance return; legacy `std::advance` remains category/tag based and requires `iterator_traits`.

### Assessment

Review means re-performing these, not re-reading the card.

- [ ] From an empty file, implement the numbered spec in section 2 without looking; compile with `-std=c++20 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined`; output matches the seven lines.
- [ ] State the signature, return type, and complexity of `std::advance` for input, forward, bidirectional, random-access, and output iterators.
- [ ] Reproduce Trap 1; explain why `auto jt = std::advance(it, n)` does not compile and rewrite it with `std::advance` plus `std::next`.
- [ ] Reproduce Trap 2; explain why negative `n` is allowed for bidirectional/random access and why `std::prev` rejects forward iterators at compile time.
- [ ] Reproduce Trap 3; show the difference between holding `end()` and advancing past it, and state the precondition for negative `n` at `begin()`.
- [ ] Reproduce Trap 4 with a timing or operation-count argument; rewrite the loop using an incrementally advanced iterator or a `std::vector`.
- [ ] Reproduce Trap 5 under ASan; fix it once with `reserve()` and once by reacquiring `begin()`.
- [ ] Rewrite a loop that calls `std::advance(begin(), i)` on a `std::list` to use an iterator advanced once per iteration; compare the complexity.
- [ ] Compare `std::advance`, `std::next`, `std::prev`, `std::distance`, and `std::ranges::advance`; choose one for each of four scenarios.
- [ ] 10-minute closed-book: implement a tag-dispatched `my_advance` for random-access, bidirectional, and forward iterators, and test it against `std::advance` on `vector`, `list`, and `forward_list`.
