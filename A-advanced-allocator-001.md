---
axis: A
scenario: custom-allocator
syntax: "Allocator named requirement / std::allocator_traits"
difficulty: advanced
status: draft
last_reviewed: 2026-12-14
---

# A — Allocator named requirement (custom allocator)

**Axis A — Build.** Prerequisite: `C-intermediate-requirements-001.md` for Named Requirements vs concepts, and `B-advanced-vector-002.md` for how a container owns `_Vector_impl` (allocator plus pointer state). Scope: the `Allocator` Named Requirement, a minimal stateful allocator, `std::allocator_traits`, rebinding, equality, propagation traits, and allocation/alignment traps. **Out of scope:** writing a production thread-safe pool allocator, `std::pmr::memory_resource` internals, fancy-pointer implementations, allocator-aware container internals beyond `std::vector` and `std::list`, and allocator debugging modes.

## 1. Define

An `Allocator` is a copyable, equality-comparable policy object that allocates and releases raw storage for arrays of objects (`allocate(n)` / `deallocate(p, n)`), can be rebound to another element type, and keeps its copy/move operations and equality comparisons non-throwing; the container — through `std::allocator_traits` — constructs and destroys the elements, while allocator equality defines which allocator instances may deallocate each other's storage.

## 2. Implement

Write a program that:

1. defines `AllocStats` and a stateful `CountingAllocator<T>` whose copies and rebound copies share a `std::shared_ptr<AllocStats>`;
2. implements `value_type`, `allocate`, `deallocate`, a templated converting constructor, non-destructive move operations, and equality/inequality across rebound types;
3. lets `std::allocator_traits` supply the default pointer, size, difference, rebind, construct, and destroy machinery, and checks the allocator requirements with `static_assert`;
4. uses the allocator with `std::vector<int, CountingAllocator<int>>`, reserves 4 elements, pushes 4 values, and observes live allocation statistics;
5. lets the vector leave scope and checks that the allocation was deallocated exactly once with `live_bytes == 0`;
6. checks that `CountingAllocator<int>` and `CountingAllocator<long>` sharing the same statistics compare equal, a fresh allocator does not compare equal, and moving an allocator leaves both allocators equal;
7. prints the observations.

Reference implementation (write your own first):

```bash
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror \
    -fsanitize=address,undefined allocator_probe.cpp -o allocator_probe
./allocator_probe
```

```cpp
// allocator_probe.cpp
#include <cassert>
#include <concepts>
#include <cstddef>
#include <iostream>
#include <limits>
#include <memory>
#include <new>
#include <type_traits>
#include <utility>
#include <vector>

struct AllocStats {
    std::size_t allocations = 0;
    std::size_t deallocations = 0;
    std::size_t live_bytes = 0;
    std::size_t total_bytes = 0;
};

template <class T>
class CountingAllocator {
    std::shared_ptr<AllocStats> stats_;

public:
    using value_type = T;
    using is_always_equal = std::false_type;

    CountingAllocator() : stats_(std::make_shared<AllocStats>()) {}
    explicit CountingAllocator(std::shared_ptr<AllocStats> stats) noexcept
        : stats_(std::move(stats)) {}

    CountingAllocator(const CountingAllocator&) noexcept = default;
    CountingAllocator& operator=(const CountingAllocator&) noexcept = default;

    // Allocator move operations must not steal state: the source stays equal.
    CountingAllocator(CountingAllocator&& other) noexcept
        : stats_(other.stats_) {}
    CountingAllocator& operator=(CountingAllocator&& other) noexcept {
        if (this != &other) stats_ = other.stats_;
        return *this;
    }

    template <class U>
    CountingAllocator(const CountingAllocator<U>& other) noexcept
        : stats_(other.shared_stats()) {}

    const std::shared_ptr<AllocStats>& shared_stats() const noexcept {
        return stats_;
    }

    [[nodiscard]] T* allocate(std::size_t n) {
        if (n > std::numeric_limits<std::size_t>::max() / sizeof(T))
            throw std::bad_array_new_length();
        T* p = std::allocator<T>{}.allocate(n);
        stats_->allocations++;
        stats_->live_bytes += n * sizeof(T);
        stats_->total_bytes += n * sizeof(T);
        return p;
    }

    void deallocate(T* p, std::size_t n) noexcept {
        if (p) {
            stats_->deallocations++;
            stats_->live_bytes -= n * sizeof(T);
        }
        std::allocator<T>{}.deallocate(p, n);
    }
};

template <class T, class U>
bool operator==(const CountingAllocator<T>& a,
                const CountingAllocator<U>& b) noexcept {
    return a.shared_stats() == b.shared_stats();
}

template <class T, class U>
bool operator!=(const CountingAllocator<T>& a,
                const CountingAllocator<U>& b) noexcept {
    return !(a == b);
}

int main() {
    using Alloc = CountingAllocator<int>;
    using Traits = std::allocator_traits<Alloc>;

    static_assert(std::copy_constructible<Alloc>);
    static_assert(std::equality_comparable<Alloc>);
    static_assert(std::is_nothrow_copy_constructible_v<Alloc>);
    static_assert(std::is_nothrow_move_constructible_v<Alloc>);
    static_assert(std::is_nothrow_copy_assignable_v<Alloc>);
    static_assert(std::is_nothrow_move_assignable_v<Alloc>);
    static_assert(std::is_nothrow_swappable_v<Alloc>);
    static_assert(std::is_same_v<Traits::value_type, int>);
    static_assert(std::is_same_v<Traits::pointer, int*>);
    static_assert(std::is_same_v<Traits::rebind_alloc<long>, CountingAllocator<long>>);
    static_assert(!Traits::is_always_equal::value);

    auto stats = std::make_shared<AllocStats>();

    {
        std::vector<int, Alloc> v(Alloc{stats});
        v.reserve(4);
        v.push_back(10);
        v.push_back(20);
        v.push_back(30);
        v.push_back(40);
        assert(v.size() == 4);
        assert(v[0] == 10 && v[3] == 40);
        std::cout << "vector_size=" << v.size() << '\n';
        std::cout << "while_alive allocations=" << stats->allocations
                  << " deallocations=" << stats->deallocations
                  << " live_bytes=" << stats->live_bytes << '\n';
    }

    assert(stats->allocations == 1);
    assert(stats->deallocations == 1);
    assert(stats->live_bytes == 0);
    std::cout << "after_scope allocations=" << stats->allocations
              << " deallocations=" << stats->deallocations
              << " live_bytes=" << stats->live_bytes
              << " total_bytes=" << stats->total_bytes << '\n';

    Alloc a{stats};
    CountingAllocator<long> b{stats};
    Alloc c;
    assert(a == b);
    assert(a != c);
    Alloc moved(std::move(a));
    assert(moved == a);
    std::cout << "rebound_equal=" << (a == b ? "yes" : "no") << '\n';
    std::cout << "fresh_equal=" << (a == c ? "yes" : "no") << '\n';
    std::cout << "moved_equal=" << (moved == a ? "yes" : "no") << '\n';
}
```

Expected output (GCC 15.2, libstdc++):

```text
vector_size=4
while_alive allocations=1 deallocations=0 live_bytes=16
after_scope allocations=1 deallocations=1 live_bytes=0 total_bytes=16
rebound_equal=yes
fresh_equal=no
moved_equal=yes
```

Why this works:

- `std::vector` calls `std::allocator_traits<Alloc>::allocate` and `deallocate`; it does not require `CountingAllocator` to define `pointer`, `size_type`, `difference_type`, `rebind`, `construct`, or `destroy`.
- Because `CountingAllocator` is a template with one type parameter, `allocator_traits` automatically rebinds `CountingAllocator<int>` to `CountingAllocator<long>`.
- Copies and rebound copies share the same `AllocStats`, so they compare equal and can safely deallocate each other's storage.
- `reserve(4)` allocates 16 bytes once; pushing 4 elements constructs elements in that raw storage without reallocating; the vector's destructor destroys the elements and calls `deallocate` once, so `live_bytes` returns to 0.
- `Alloc moved(std::move(a))` copies the shared pointer instead of stealing it, keeping `moved == a` and leaving `a` usable.

## 3. Recite

### The Allocator Named Requirement

| Piece | Required? | Contract |
|---|---|---|
| `value_type` | Required | Must name the element type `T` (a cv-unqualified object type) |
| `allocate(n)` | Required | Returns storage suitable for `T[n]`, creates the array object but does not construct elements; throws on failure; `n == 0` return value is unspecified |
| `deallocate(p, n)` | Required | Releases storage from a previous `allocate`; `p` must be valid and `n` must match; must not throw |
| `a == b` and `a != b` | Required | Equality is reflexive, symmetric, transitive, and non-throwing; `a == b` is true only if storage from `a` can be deallocated through `b` |
| Copy operations | Required | Copy construction and assignment are valid and non-throwing; copies compare equal |
| Move operations | Required | Move construction is non-throwing and leaves the source unchanged and equal; keep move assignment non-destructive too |
| Converting constructor `template<class U> A(const A<U>&)` | Required for rebinding | Rebound allocators share the resource and compare equal: `B(a) == b` and `A(b) == a` |
| `pointer`, `const_pointer`, `void_pointer`, `const_void_pointer`, `size_type`, `difference_type` | Optional | `allocator_traits` supplies defaults; a custom `pointer` is a fancy pointer and must meet `NullablePointer`, `LegacyRandomAccessIterator`, and `LegacyContiguousIterator` |
| `rebind<U>::other` | Optional for `SomeAllocator<T, Args...>` | `allocator_traits` rebinds automatically for a template of that form; a non-template allocator must provide `rebind` |
| `is_always_equal` | Optional | `std::true_type` only if any two instances always compare equal; a stateful allocator should be `std::false_type` |
| `propagate_on_container_copy_assignment`, `propagate_on_container_move_assignment`, `propagate_on_container_swap` | Optional | Default to `false_type`; when `true_type`, the corresponding allocator operation must be non-throwing and the allocator is copied/moved/swapped with the container |
| `select_on_container_copy_construction()` | Optional | Chooses the allocator for a copy-constructed container; `allocator_traits` supplies the default |
| `max_size()`, `construct()`, `destroy()` | Optional | `allocator_traits` supplies defaults; `std::allocator`'s `construct`/`destroy`/`address` members were removed in C++20, so use `std::construct_at` / `allocator_traits` |
| `allocate(n, hint)` | Optional | Hint is not dereferenced; an allocator may ignore it |
| `allocate_at_least(n)` | Optional since C++23 | Returns `std::allocation_result<pointer>` with count at least `n`; `allocator_traits` synthesizes it from `allocate` when absent |

### Use `std::allocator_traits`, not raw member calls

| Need | Generic call |
|---|---|
| Allocate raw storage | `Traits::allocate(a, n)` |
| Release raw storage | `Traits::deallocate(a, p, n)` |
| Construct an element in raw storage | `Traits::construct(a, p, args...)` |
| Destroy an element | `Traits::destroy(a, p)` |
| Rebind to another element type | `typename Traits::rebind_alloc<U>` |
| Maximum allocation size | `Traits::max_size(a)` |
| Detect propagation behavior | `Traits::propagate_on_container_swap::value` and the copy/move variants |
| Detect always-equal allocators | `Traits::is_always_equal::value` |
| Choose allocator for a copy | `Traits::select_on_container_copy_construction(a)` |

### Stateful vs stateless

| Kind | Example | Equality | Container impact |
|---|---|---|---|
| Stateless | Empty `template<class T> struct MyAlloc { using value_type = T; ... };` over global `new`/`delete` | All instances compare equal | Empty-base optimization can keep `sizeof(std::vector<int>) == 24`; `is_always_equal = true_type` is appropriate |
| Stateful | `CountingAllocator` with `shared_ptr<AllocStats>`, pool pointer, or `memory_resource*` | Equal exactly when they share the same resource | Copies and rebound copies share the resource; distinct resources compare unequal; containers store allocator state |

### Minimal allocator checklist

1. Set `using value_type = T;` and make the class a template over `T` when you want automatic `rebind`.
2. Implement `allocate(n)` with an overflow check and storage alignment for `T`; implement `deallocate(p, n)` with matching `n` and `noexcept`.
3. Make copy/move construction and assignment non-throwing and non-destructive; provide the templated converting constructor so rebound allocators share the resource.
4. Define `operator==` and `operator!=` as non-throwing resource-identity comparisons; set `is_always_equal` to `false_type` for stateful allocators.
5. Use `std::allocator_traits` for pointer/size/difference aliases, rebinding, construction, destruction, and max size instead of hand-writing optional members.
6. Add propagation traits only when your resource semantics require the container to copy, move, or swap the allocator itself.

## 4. Traps

Each snippet is a fragment unless marked complete: wrap it in a function and add the headers it uses. Do not just read these; compile them and observe.

### Trap 1 — `allocate` must return raw storage, not constructed objects

`new T[n]` default-constructs `n` objects; the container then constructs elements over them with placement new, and `delete[]` destroys elements after the container has already destroyed them.

Complete file:

```cpp
#include <iostream>
#include <string>
#include <vector>

template <class T>
struct BadAllocator {
    using value_type = T;
    T* allocate(std::size_t n) { return new T[n]; }       // constructs elements
    void deallocate(T* p, std::size_t) noexcept { delete[] p; }
};

template <class T, class U>
bool operator==(const BadAllocator<T>&, const BadAllocator<U>&) { return true; }
template <class T, class U>
bool operator!=(const BadAllocator<T>&, const BadAllocator<U>&) { return false; }

int main() {
    std::vector<std::string, BadAllocator<std::string>> v;
    v.emplace_back("a very long string that defeats small string optimization 1234567890");
    v.emplace_back("another very long string that defeats small string optimization 1234567890");
    std::cout << v[0].size() << ' ' << v[1].size() << '\n';
}
```

```bash
g++ -std=c++20 -g -fsanitize=address -fno-omit-frame-pointer \
    bad_allocator.cpp -o bad_allocator
./bad_allocator
```

ASan reports a **double-free** in `BadAllocator<std::string>::deallocate`. Short strings may hide the bug through small-string optimization; long strings make the second destruction hit freed heap memory.

**Why:** `allocate` must create uninitialized storage only; constructing and destroying objects is the container's job through `allocator_traits::construct`/`destroy`. Use `std::allocator<T>::allocate`, `::operator new`, or `std::malloc` for raw storage and a matching deallocation function.

### Trap 2 — an allocator move must not steal its state

```cpp
struct Stats { int allocations = 0; };

struct NaiveAllocator {
    using value_type = int;
    std::shared_ptr<Stats> stats = std::make_shared<Stats>();

    NaiveAllocator() = default;
    NaiveAllocator(const NaiveAllocator&) noexcept = default;
    NaiveAllocator(NaiveAllocator&&) noexcept = default;  // BUG: moves the shared_ptr
};

bool operator==(const NaiveAllocator& a, const NaiveAllocator& b) noexcept {
    return a.stats == b.stats;
}

NaiveAllocator a;
NaiveAllocator b(std::move(a));
assert(a == b);   // fails: a.stats became null
```

**Why:** the Allocator requirement says move-constructing an allocator leaves the source unchanged and equal to the result; moving a `shared_ptr` or pool pointer out of the allocator breaks that, empties the source, and can crash on its next `allocate`/`deallocate`. Allocator move operations should copy the resource handle, not steal it.

### Trap 3 — stateful equality must reflect interchangeable deallocation

```cpp
struct TagStats { std::size_t alloc_n = 0, dealloc_n = 0; };

template <class T>
struct TagAllocator {
    using value_type = T;
    using is_always_equal = std::false_type;
    TagStats* stats;
    explicit TagAllocator(TagStats* s) : stats(s) {}
    template <class U>
    TagAllocator(const TagAllocator<U>& other) noexcept : stats(other.stats) {}
    T* allocate(std::size_t n) {
        stats->alloc_n += n;
        return std::allocator<T>{}.allocate(n);
    }
    void deallocate(T* p, std::size_t n) noexcept {
        stats->dealloc_n += n;
        std::allocator<T>{}.deallocate(p, n);
    }
};

template <class T, class U>
bool operator==(const TagAllocator<T>&, const TagAllocator<U>&) noexcept {
    return true;  // BUG: ignores stats
}
template <class T, class U>
bool operator!=(const TagAllocator<T>& a, const TagAllocator<U>& b) noexcept {
    return !(a == b);
}
```

Complete `main`:

```cpp
int main() {
    TagStats as, bs;
    {
        std::vector<int, TagAllocator<int>> va(TagAllocator<int>{&as});
        std::vector<int, TagAllocator<int>> vb(TagAllocator<int>{&bs});
        va.reserve(1);
        va.push_back(1);
        vb.reserve(4);
        vb.push_back(2);
        va.swap(vb);   // propagation is false, yet equality lied
    }
    std::cout << "a: alloc=" << as.alloc_n << " dealloc=" << as.dealloc_n << '\n';
    std::cout << "b: alloc=" << bs.alloc_n << " dealloc=" << bs.dealloc_n << '\n';
}
```

Output:

```text
a: alloc=1 dealloc=4
b: alloc=4 dealloc=1
```

**Why:** the `Allocator` requirement says `a == b` is true only if storage allocated by `a` can be deallocated through `b`; here `as` allocated 1 element but its allocator deallocated 4 elements from `bs`'s buffer, and vice versa. With real pools or arenas this corrupts memory or crashes. Compare the resource identity (or for stateless allocators return `true` and set `is_always_equal = true_type`). Also remember if `propagate_on_container_swap` is `false` and the allocators do not compare equal, swapping the containers has undefined behavior; opt into propagation only when the allocator is nothrow-swappable.

### Trap 4 — a non-template allocator needs `rebind`

```cpp
#include <cstddef>
#include <list>
#include <memory>

struct IntAllocator {
    using value_type = int;
    int* allocate(std::size_t n) { return std::allocator<int>{}.allocate(n); }
    void deallocate(int* p, std::size_t n) noexcept {
        std::allocator<int>{}.deallocate(p, n);
    }
};
bool operator==(const IntAllocator&, const IntAllocator&) noexcept { return true; }
bool operator!=(const IntAllocator&, const IntAllocator&) noexcept { return false; }

int main() {
    std::list<int, IntAllocator> xs;   // compile error: cannot rebind to the node type
    xs.push_back(1);
}
```

**Why:** `std::list` must allocate its node type, not `int`; it asks `std::allocator_traits<IntAllocator>::rebind_alloc<node>`. `allocator_traits` can infer rebinding only for a template of the form `SomeAllocator<T, Args...>`; a non-template allocator must provide `template<class U> struct rebind { using other = ...; };`. Also keep `value_type` consistent with the element type: a rebound allocator must have its own `value_type = U`, share the resource, compare equal to the original, and convert between types non-throwing.

### Trap 5 — the allocation size can overflow and alignment can be too small

```cpp
template <class T>
struct UnsafeAllocator {
    using value_type = T;
    T* allocate(std::size_t n) {
        return static_cast<T*>(::operator new(n * sizeof(T)));  // overflow!
    }
    void deallocate(T* p, std::size_t) noexcept { ::operator delete(p); }
};

UnsafeAllocator<int> a;
const std::size_t impossible =
    std::numeric_limits<std::size_t>::max() / sizeof(int) + 1;
int* p = a.allocate(impossible);   // n * sizeof(int) wraps to 0
std::cout << "allocated=" << (p != nullptr ? "yes" : "no") << '\n';  // allocated=yes
```

**Why:** the product `n * sizeof(T)` wraps for an impossibly large request, so the allocator returns a small pointer instead of throwing; the container may then write far past it. Check `n > max_size() / sizeof(T)` and throw `std::bad_array_new_length` or `std::bad_alloc`. Use storage properly aligned for `T`: plain `::operator new(size)` guarantees only default alignment, not over-alignment such as `alignas(64)`; use `std::allocator<T>::allocate` or aligned `::operator new(n * sizeof(T), std::align_val_t{alignof(T)})` with matching aligned delete.

## 5. Misc

### Choosing the allocator strategy

- Start with `std::allocator<T>`; it is stateless, satisfies the Allocator requirement, and keeps container layout small through empty-base optimization. Its own interface is covered in `A-starter-allocator-002.md`.
- Use `std::pmr::polymorphic_allocator<T>` with a `std::pmr::memory_resource` when the allocation policy must be chosen at runtime or shared across containers; use `std::pmr::vector<T>` for the common case. Equality compares the resource pointer.
- Write a custom allocator for a concrete purpose: fixed-size pools, arenas, tracking/leak diagnostics, embedded allocation, or teaching the contract — not merely to wrap `new`/`delete` without a reason.
- Use `std::scoped_allocator_adaptor` when a container's elements are themselves allocator-aware containers.

### Container interaction rules

- The allocator type is part of the container type (`std::vector<T, Alloc>`); two allocators of the same type can still be unequal and refer to different resources.
- Containers store an allocator copy. Copy-construction chooses the new allocator via `allocator_traits::select_on_container_copy_construction`.
- `propagate_on_container_move_assignment = false_type` with unequal allocators prevents buffer stealing; the container moves elements individually. `true_type` propagates the allocator and allows the buffer to transfer.
- `propagate_on_container_swap = false_type` with unequal allocators makes `swap` undefined behavior; if you set it to `true_type`, the allocator must be `Swappable` and swapping must not throw.
- A stateful allocator's equality should be cheap and non-throwing; comparing shared resource handles is the usual pattern.
- `is_always_equal` must be truthful: returning `true_type` for a stateful allocator whose instances can differ turns a safety check into a wrong deallocation.

### Lifetime, storage, and exception safety

- `allocate(n)` creates storage for `T[n]` and does not call any `T` constructor; `deallocate(p, n)` must receive the same `p` and matching `n` and must not throw.
- Let the container drive construction and destruction through `allocator_traits::construct` and `destroy`; do not call constructors in `allocate`.
- If constructing the 5th element throws during reallocation, the container destroys the already-constructed elements and deallocates the new buffer through the same allocator; your `deallocate` must therefore be safe for that cleanup path.
- Handle `n == 0` without dereferencing storage; the return value is unspecified but must be usable with `deallocate` as required by the traits.
- For over-aligned `T`, aligned storage is mandatory; misaligned storage is UB even if the bytes are allocated.
- Allocator completeness (since C++17): the allocator type and all `allocator_traits` member types except `value_type` must be complete even when `T` is incomplete; keep allocator state independent of `sizeof(T)` when you need containers of incomplete types.

### Fancy pointers and optional members

- Most allocators can let `allocator_traits` define `pointer = T*`, `size_type = std::size_t`, and `difference_type = std::ptrdiff_t`.
- A custom `pointer` is a fancy pointer and must support `NullablePointer`, `LegacyRandomAccessIterator`, `LegacyContiguousIterator`, conversions among pointer types, `*`, `->`, and `pointer_traits::pointer_to`; use `std::to_address` to recover a raw address.
- Do not hand-write `construct`, `destroy`, `max_size`, `select_on_container_copy_construction`, or rebind unless you need to customize them; prefer the `allocator_traits` defaults.
- `allocate_at_least(n)` matters for containers that can use spare capacity (C++23); it is optional, and `allocator_traits` falls back to `allocate(n)` returning `{p, n}`.

### Assessment

Review means re-performing these, not re-reading the card.

- [ ] From an empty file, implement the `CountingAllocator` program in section 2 without looking; compile with `-std=c++20 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined`; output matches the six lines.
- [ ] List the required and optional pieces of the `Allocator` Named Requirement and say what `std::allocator_traits` supplies for each optional piece.
- [ ] Explain why `allocate(n)` returns raw storage and why `deallocate(p, n)` must be `noexcept` with matching `n`.
- [ ] Reproduce Trap 1 under ASan with long strings; explain the double-free and fix `BadAllocator` by using raw storage and matching deallocation.
- [ ] Reproduce Trap 2; explain the allocator move-construction requirement (source unchanged and equal) and fix the move operations.
- [ ] Reproduce Trap 3; fix equality to compare the resource; explain why `swap` between unequal allocators with `propagate_on_container_swap = false_type` is undefined behavior.
- [ ] Reproduce Trap 4 by making the allocator templated or adding `rebind`; successfully use it with `std::list<int, ...>` and check rebound equality.
- [ ] Reproduce Trap 5; add overflow checking and aligned allocation for a `struct alignas(64)` type; verify an impossible request throws and the returned pointer is 64-byte aligned.
- [ ] Given three scenarios (default dynamic storage, runtime-selected memory resource, fixed-size pool with tracking), choose among `std::allocator`, `std::pmr::polymorphic_allocator`, and a custom allocator; justify each.
- [ ] Explain how `std::vector` uses `allocator_traits` for rebinding, construction/destruction, and move assignment; connect this to the `_Vector_impl` layering in `B-advanced-vector-002.md`.
- [ ] 20-minute closed-book: write a minimal stateful allocator that satisfies the `Allocator` Named Requirement, use it with both `std::vector` and `std::list`, and print allocation/deallocation counts.
