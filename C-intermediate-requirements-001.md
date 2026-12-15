---
axis: C
scenario: requirements-and-concepts
syntax: "Named Requirements / concepts"
difficulty: intermediate
status: draft
last_reviewed: 2026-12-14
---

# C — Named Requirements

**Axis C — Judge.** Prerequisite: templates, basic STL containers and iterators, and C++20 concepts. Scope: what C++ Named Requirements are, how they differ from traits and concepts, how to read a requirement table, and how to decide whether a type really satisfies a requirement. **Out of scope:** memorizing every named requirement in the standard, allocator implementation details, ranges customization points, and writing full iterator classes.

## 1. Define

C++ Named Requirements are the standard's named contracts for types used with library components — such as `MoveConstructible`, `Swappable`, `Predicate`, `Container`, `SequenceContainer`, and `LegacyRandomAccessIterator` — combining expression validity with semantic laws, complexity, invalidation, and exception guarantees; they are specification prose, not a language declaration, and traits or C++20 concepts check only part of the contract.

## 2. Implement

Write a program that:

1. defines `Token` with a default constructor, copy/move operations, equality, and a `noexcept` swap;
2. uses `static_assert` to prove `Token` models `std::regular`, and is nothrow-move-constructible and nothrow-swappable;
3. defines `MoveOnly` and asserts `std::movable<MoveOnly>` is true while `std::copyable<MoveOnly>` is false;
4. defines `Liar`, whose `operator==` always returns `false`, and shows that `std::equality_comparable<Liar>` still passes because the compiler cannot check equality laws;
5. checks that `std::vector<int>::iterator` has the `std::random_access_iterator_tag` as its legacy `iterator_category` and models the C++20 `std::random_access_iterator` concept;
6. prints the observations, noting which ones are compiler-checked and which are runtime semantics.

Reference implementation (write your own first):

```bash
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror \
    named_requirements.cpp -o named_requirements
./named_requirements
```

```cpp
// named_requirements.cpp
#include <cassert>
#include <concepts>
#include <iostream>
#include <iterator>
#include <type_traits>
#include <utility>
#include <vector>

struct Token {
    int value = 0;
    Token() = default;
    explicit Token(int v) : value(v) {}
    Token(const Token&) = default;
    Token(Token&&) noexcept = default;
    Token& operator=(const Token&) = default;
    Token& operator=(Token&&) noexcept = default;
    ~Token() = default;
    friend bool operator==(const Token&, const Token&) = default;
    friend void swap(Token& a, Token& b) noexcept {
        using std::swap;
        swap(a.value, b.value);
    }
};

struct MoveOnly {
    MoveOnly() = default;
    MoveOnly(const MoveOnly&) = delete;
    MoveOnly& operator=(const MoveOnly&) = delete;
    MoveOnly(MoveOnly&&) = default;
    MoveOnly& operator=(MoveOnly&&) = default;
};

struct Liar {
    int value = 0;
    friend bool operator==(const Liar&, const Liar&) { return false; }
};

template <std::regular T>
T pick(const T& a, const T& b) {
    return a == b ? a : b;
}

int main() {
    static_assert(std::regular<Token>);
    static_assert(std::is_nothrow_move_constructible_v<Token>);
    static_assert(std::is_nothrow_swappable_v<Token>);
    static_assert(std::movable<MoveOnly>);
    static_assert(!std::copyable<MoveOnly>);
    static_assert(std::equality_comparable<Liar>);  // syntax only!

    Token a{1};
    Token b{2};
    assert(pick(a, a).value == 1);
    assert(pick(a, b).value == 2);

    Liar x;
    const bool liar_self_equal = (x == x);

    using It = std::vector<int>::iterator;
    using Cat = typename std::iterator_traits<It>::iterator_category;
    static_assert(std::is_base_of_v<std::random_access_iterator_tag, Cat>);
    static_assert(std::random_access_iterator<It>);

    std::cout << "regular<Token>=yes\n";
    std::cout << "copyable<MoveOnly>=no\n";
    std::cout << "equality_comparable<Liar>=yes\n";
    std::cout << "liar_self_equal=" << (liar_self_equal ? "yes" : "no") << '\n';
    std::cout << "vector_iterator_legacy_category=random_access\n";
    std::cout << "vector_iterator_random_access_concept=yes\n";
}
```

Expected output (GCC 15.2, libstdc++):

```text
regular<Token>=yes
copyable<MoveOnly>=no
equality_comparable<Liar>=yes
liar_self_equal=no
vector_iterator_legacy_category=random_access
vector_iterator_random_access_concept=yes
```

The last observation is the point: `std::equality_comparable<Liar>` passed at compile time, yet `x == x` is `false`. A concept proved the expression is well-formed; it did not and could not prove the `EqualityComparable` semantic requirement that equality is reflexive.

## 3. Recite

### Three layers of checking

| Layer | Examples | What the compiler checks | What it cannot check |
|---|---|---|---|
| Named Requirement | `MoveConstructible`, `Swappable`, `Predicate`, `Container`, `LegacyRandomAccessIterator` | Nothing directly; it is a named standard contract | Laws, complexity, invalidation, exception guarantees |
| Type trait | `std::is_move_constructible_v`, `std::is_nothrow_swappable_v`, `std::is_trivially_copyable_v` | A type property or whether an expression is well-formed | Whether the operation behaves as named or has the promised cost |
| C++20 concept | `std::regular`, `std::equality_comparable`, `std::random_access_iterator`, `std::strict_weak_order` | Constraints in a `requires`-expression for overload resolution and diagnostics | General semantic laws such as transitivity or strict weak ordering |

A concept is a compiler-checked constraint; a Named Requirement is the underlying contract. Satisfying the concept is necessary, not sufficient.

### Common Named Requirements and their modern checks

| Named Requirement | Contract in one line | Modern check or note |
|---|---|---|
| `Destructible` | `u.~T()` is valid and does not throw | `std::destructible` |
| `DefaultConstructible` | Default initialization and value initialization are valid | `std::default_initializable` |
| `MoveConstructible` | `T u = rv;` and `T(rv)` are valid; `rv` remains valid | `std::move_constructible`; `std::movable` adds assignability |
| `CopyConstructible` | `T u = a;` and `T(a)` are valid | `std::copy_constructible`; `std::copyable` adds assignment |
| `MoveAssignable` / `CopyAssignable` | `u = rv;` / `u = a;` are valid | `std::assignable_from<T&, T>` / `std::copyable` |
| `Swappable` | `swap(a, b)` is valid and exchanges the values | `std::swappable` (well-formedness only) |
| `EqualityComparable` | `==` and `!=` yield bool-testable results and obey equivalence laws | `std::equality_comparable` (expression check only) |
| `LessThanComparable` | `<` yields a bool-testable result and is a strict weak ordering | `std::totally_ordered` for full ordering; `std::strict_weak_order` for comparators |
| `Predicate` | Callable with the argument(s), result convertible to bool | `std::predicate` (not truth semantics) |
| `Compare` | Callable comparator that establishes a strict weak ordering | `std::strict_weak_order` (does not verify the ordering) |
| `Hash` | `std::hash<T>` is callable; equal keys produce equal hashes | `std::hash` specialization; no general concept |
| `Allocator` | Allocates, deallocates, and satisfies `allocator_traits` requirements | `Allocator` requirement plus `std::allocator_traits` |
| `Container` / `SequenceContainer` | Required typedefs, member functions, complexity, and exception rules for a sequence of elements | No single standard concept; `std::ranges::range` covers only `begin`/`end` |
| `LegacyIterator` | Basic single-pass iterator operations and traits | `std::input_or_output_iterator` is only a modern baseline |
| `LegacyForwardIterator` | Multi-pass forward traversal and default construction | `std::forward_iterator` |
| `LegacyBidirectionalIterator` | Forward traversal plus decrement | `std::bidirectional_iterator` |
| `LegacyRandomAccessIterator` | Bidirectional traversal plus `+`, `-`, `[]`, `<`, and constant-time jumps | `std::random_access_iterator` |
| `LegacyContiguousIterator` | Random access with contiguous element storage | `std::contiguous_iterator` |
| `TriviallyCopyable` | Object representation can be copied as bytes with `memcpy`/`memmove` | `std::is_trivially_copyable` |
| `StandardLayoutType` | Layout is predictable for interoperating with other languages or low-level code | `std::is_standard_layout` |

The `Legacy` prefix was added in C++20 to distinguish the old iterator requirement tables from the new `std::` concepts; both coexist in the standard. An API documented as requiring `LegacyRandomAccessIterator` may still inspect `iterator_traits<I>::iterator_category`, so the modern concept alone is not always a substitute.

### Reading any Named Requirement

1. **Name the requirement** in the standard or on cppreference; do not guess from a similar concept name.
2. **List the expressions** it requires (constructible, assignable, callable, iterable, indexable) and test them with traits/concepts/`static_assert`.
3. **List the semantic laws** (equality/ordering, moved-from validity, stability, proxy behavior) and test them at runtime under sanitizers.
4. **List the library-level guarantees** (amortized complexity, invalidation, exception safety) and check them against the specific operation.
5. **State the boundary:** what the compiler proves, what your tests prove, and what remains a precondition on the caller.

## 4. Traps

Each snippet is a fragment unless marked complete: wrap it in a function and add the headers it uses (`<concepts>`, `<cstddef>`, `<iterator>`, `<type_traits>`, `<utility>`, etc.). Do not just read these; compile them and observe.

### Trap 1 — a concept does not prove equality semantics

```cpp
struct Liar {
    int value = 0;
    friend bool operator==(const Liar&, const Liar&) { return false; }
};

static_assert(std::equality_comparable<Liar>);   // passes
Liar x;
assert(x == x);                                   // fails at runtime
```

**Why:** `std::equality_comparable` checks that `==` and `!=` are usable and bool-testable; the `EqualityComparable` Named Requirement also requires reflexivity, symmetry, transitivity, and consistency with `!=`, which no compiler can generally decide. Broken equality makes ordered containers, `find`, and deduplication misbehave.

### Trap 2 — `is_move_constructible` does not mean a noexcept move constructor exists

```cpp
struct CopyOnly {
    CopyOnly() = default;
    CopyOnly(const CopyOnly&) {}
};

static_assert(std::is_move_constructible_v<CopyOnly>);          // true
static_assert(!std::is_nothrow_move_constructible_v<CopyOnly>); // true
```

**Why:** `std::is_move_constructible_v<T>` tests whether `T` can be constructed from an rvalue; a `const T&` copy constructor can bind that rvalue, so the trait is true even though there is no move constructor and the copy may throw. Use `std::is_nothrow_move_constructible_v<T>` (and define a real `noexcept` move) when vector reallocation and exception guarantees depend on it.

### Trap 3 — `strict_weak_order` accepts a comparator that is not a strict weak ordering

```cpp
auto le = [](int a, int b) { return a <= b; };
static_assert(std::strict_weak_order<decltype(le), int, int>);  // passes

std::vector<int> v{2, 1, 2, 1};
std::sort(v.begin(), v.end(), le);   // violates Compare: UB
```

**Why:** the `Compare` Named Requirement demands a strict weak ordering: irreflexive (`comp(x, x)` is false), asymmetric, transitive, and transitive on incomparability. `std::strict_weak_order` only checks that the callable is usable as a boolean predicate; `<=` fails irreflexivity for equal values, so `std::sort` runs with a violated precondition and its behavior is undefined. Use `<` (or `std::less<>`).

### Trap 4 — an iterator category tag is not a `LegacyRandomAccessIterator`

```cpp
struct FakeIter {
    using iterator_category = std::random_access_iterator_tag;
    using value_type = int;
    using difference_type = std::ptrdiff_t;
    using pointer = int*;
    using reference = int&;
    int* p = nullptr;
    int& operator*() const { return *p; }
    FakeIter& operator++() { ++p; return *this; }
    bool operator==(const FakeIter&) const = default;
    // missing --, +, -, [], <, post-increment, etc.
};

static_assert(std::is_same_v<std::iterator_traits<FakeIter>::iterator_category,
                             std::random_access_iterator_tag>);
static_assert(!std::random_access_iterator<FakeIter>);
```

**Why:** `iterator_category` declares the intended traversal category; the `LegacyRandomAccessIterator` Named Requirement also requires the full operation set, multi-pass behavior, and valid reference/pointer semantics. A tag alone lets `iterator_traits` report "random access" while algorithms that actually use `it + n` or `it[n]` fail to compile or, worse, rely on missing semantics. Check operations with a C++20 concept or compile the algorithm you intend to call.

### Trap 5 — `is_swappable` only checks that `swap` is well-formed

```cpp
struct BadSwap { int v = 0; };
void swap(BadSwap&, BadSwap&) noexcept {}   // does nothing

static_assert(std::is_swappable_v<BadSwap>);           // passes
static_assert(std::is_nothrow_swappable_v<BadSwap>);   // passes

BadSwap x{1}, y{2};
swap(x, y);
assert(x.v == 2);   // fails: x.v is still 1
```

**Why:** the `Swappable` Named Requirement says `swap(a, b)` must exchange the values; the trait only checks that the expression is valid and, in the `nothrow` variant, that it is declared not to throw. The same gap applies to complexity, iterator invalidation, and exception-safety clauses in `Container` and the other library requirements: they are semantic obligations, not trait-checkable syntax.

## 5. Misc

### Named Requirements vs concepts in practice

- Use C++20 concepts in your own template parameters (`template <std::regular T>`, `template <std::random_access_iterator It>`) when you want compiler diagnostics and overload resolution.
- Use traits (`std::is_nothrow_move_constructible_v`, `std::is_trivially_copyable_v`) when the question is a concrete type property or an exception-specification check.
- Use Named Requirements when reading the standard, designing a library interface, or documenting the contract your own template expects beyond the syntactic constraint.
- Do not assume a type satisfies a Named Requirement just because a similarly named concept or trait passes; check the requirement table's semantic rows and complexity/exception clauses.
- Do not assume C++20 concepts replace `Legacy*` requirements: legacy algorithms, container APIs, and `iterator_traits` still speak the old named requirements, and some require `iterator_category` or legacy operations that a modern concept does not test.

### Containers and iterators

- `std::ranges::range` only requires `begin`/`end`; it is not `Container` or `SequenceContainer`. A range can be a view, read-only, or have no `size()`, `insert()`, or `erase()`.
- `std::vector<T>`'s iterator models `LegacyRandomAccessIterator`; `std::list<T>`'s iterator models `LegacyBidirectionalIterator`. Bidirectional iterators do not support `it + n` or `it[n]`.
- `std::istream_iterator` is a single-pass legacy input iterator; do not use it with algorithms that require a forward or random-access iterator (such as `std::sort` or multi-pass scans).
- `std::forward_list<T>`'s iterator models `LegacyForwardIterator`, not a bidirectional iterator; it has no `--it` or `operator[]`.
- A custom container that exposes `begin()`/`end()` and `push_back()` still needs the `Container`/`SequenceContainer` typedefs, complexity, invalidation, and exception guarantees to be used as one. Test it against the exact algorithms and operations you call.

### Designing with named requirements

- Document the named requirement your template expects and constrain the syntactic part with a concept when one exists; leave the semantic part in tests and documentation.
- When a type must be used with a standard component, start from that component's requirement table and implement the smallest complete type that satisfies it; then test the semantic rows explicitly.
- Prefer standard types that already satisfy the requirement (`std::vector`, `std::string`, `std::array`) over writing a near-miss custom type unless the custom type has a measured reason to exist.
- For ordering comparators, always use a strict weak ordering (`<`, `std::less<>`) and never `<=`; for hash types, ensure equal values produce equal hashes and equal hash values are consistent with `operator==`.
- A moved-from object must remain valid (destructible/assignable, and usable according to the type's documented guarantee); satisfying `MoveConstructible` does not specify its exact contents.
- The `Allocator` Named Requirement has a dedicated build card (`A-advanced-allocator-001.md`); the default `std::allocator` class itself is covered in `A-starter-allocator-002.md`.

### Assessment

Review means re-performing these, not re-reading the card.

- [ ] From an empty file, implement the numbered spec in section 2 without looking; compile with `-std=c++20 -Wall -Wextra -Wpedantic -Werror`; output matches the six lines in section 2.
- [ ] Explain the difference between a Named Requirement, a type trait, and a C++20 concept in one sentence each, using `EqualityComparable`, `std::is_nothrow_move_constructible_v`, and `std::regular`.
- [ ] Given five types or scenarios, name the relevant Named Requirement and the concept/trait that checks the syntax; state which part still needs a runtime or semantic test.
- [ ] Reproduce Trap 1 and show that `std::equality_comparable<Liar>` passes while `x == x` is false; explain why this breaks `std::find` or `std::unordered_set` expectations.
- [ ] Reproduce Trap 2 and explain the difference between `is_move_constructible_v` and `is_nothrow_move_constructible_v`; add a real `noexcept` move and show the trait changes.
- [ ] Reproduce Trap 3 with `<=`; explain the strict weak ordering laws it violates and why `std::sort` has undefined behavior.
- [ ] Reproduce Trap 4; list the operations a `LegacyRandomAccessIterator` needs beyond `iterator_category`; show the concept rejects `FakeIter`.
- [ ] Reproduce Trap 5; explain why `is_swappable_v` passes for a no-op `swap`; state one semantic requirement of `Container` or `SequenceContainer` that a trait cannot check.
- [ ] Read the standard's requirements for `LegacyForwardIterator` or `SequenceContainer` and write a one-page checklist splitting syntax from semantics.
- [ ] 15-minute closed-book: write a `Point` type with default/copy/move, equality, and `noexcept` swap; assert `std::regular<Point>` and `std::is_nothrow_swappable_v<Point>`; then write a concept-constrained function that accepts it.
