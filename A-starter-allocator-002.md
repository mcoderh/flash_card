---
axis: A
scenario: default-allocator
syntax: "std::allocator / std::allocator_traits"
difficulty: starter
status: draft
last_reviewed: 2026-12-14
---

# A — `std::allocator` (default allocator)

**Axis A — Build.** Prerequisite: `A-starter-vector-001.md` and basic templates. Scope: `std::allocator<T>` as the default stateless Allocator, raw storage vs object lifetime, `allocate`/`deallocate`, the `std::allocator_traits` bridge, rebinding, C++20 removals, and use by standard containers. **Out of scope:** writing a custom allocator (see `A-advanced-allocator-001.md`), the full `Allocator` Named Requirement contract, `std::pmr::memory_resource` internals, fancy pointers, and allocator-aware container implementation.

## 1. Define

`std::allocator<T>` is the stateless default Allocator template used by standard containers when no allocator is supplied: it allocates and deallocates raw, suitably aligned storage for `T[n]` backed by the global allocation functions, does not construct or destroy elements itself in C++20, and exposes its complete interface through `std::allocator_traits`.

## 2. Implement

Write a program that:

1. checks the `std::allocator<int>` associated types (`value_type`, `size_type`, `difference_type`) and the traits properties (`rebind_alloc<long>`, `is_always_equal`, `propagate_on_container_move_assignment`);
2. allocates raw storage for one `int` through `std::allocator_traits`, constructs `7` in it, reads it, destroys it, and deallocates it;
3. allocates raw storage for two `std::string` objects, constructs `"foo"` and `"bar"`, prints them, destroys both objects in reverse order, and deallocates the block;
4. verifies that `std::vector<int>` uses `std::allocator<int>` as its default allocator;
5. prints the observations.

Reference implementation (write your own first):

```bash
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror \
    -fsanitize=address,undefined std_allocator_probe.cpp -o std_allocator_probe
./std_allocator_probe
```

```cpp
// std_allocator_probe.cpp
#include <cassert>
#include <cstddef>
#include <iostream>
#include <memory>
#include <string>
#include <type_traits>
#include <vector>

int main() {
    using IntAlloc = std::allocator<int>;
    using IntTraits = std::allocator_traits<IntAlloc>;

    static_assert(std::is_same_v<IntAlloc::value_type, int>);
    static_assert(std::is_same_v<IntAlloc::size_type, std::size_t>);
    static_assert(std::is_same_v<IntAlloc::difference_type, std::ptrdiff_t>);
    static_assert(std::is_same_v<IntTraits::rebind_alloc<long>, std::allocator<long>>);
    static_assert(IntTraits::is_always_equal::value);
    static_assert(IntTraits::propagate_on_container_move_assignment::value);

    IntAlloc ints;
    int* ip = IntTraits::allocate(ints, 1);
    IntTraits::construct(ints, ip, 7);
    assert(*ip == 7);
    std::cout << "constructed=" << *ip << '\n';
    IntTraits::destroy(ints, ip);
    IntTraits::deallocate(ints, ip, 1);

    using StringAlloc = std::allocator<std::string>;
    using StringTraits = std::allocator_traits<StringAlloc>;
    StringAlloc sa;
    std::string* sp = StringTraits::allocate(sa, 2);
    StringTraits::construct(sa, sp, "foo");
    StringTraits::construct(sa, sp + 1, "bar");
    assert(sp[0] == "foo" && sp[1] == "bar");
    std::cout << "strings=" << sp[0] << ' ' << sp[1] << '\n';
    StringTraits::destroy(sa, sp + 1);
    StringTraits::destroy(sa, sp);
    StringTraits::deallocate(sa, sp, 2);

    std::vector<int> v{1, 2, 3};
    static_assert(std::is_same_v<decltype(v.get_allocator()), std::allocator<int>>);
    std::cout << "rebound=allocator<long>\n";
    std::cout << "always_equal=yes\n";
    std::cout << "default_vector_allocator=yes\n";
}
```

Expected output (GCC 15.2, libstdc++):

```text
constructed=7
strings=foo bar
rebound=allocator<long>
always_equal=yes
default_vector_allocator=yes
```

The important split is:

```text
allocate           -> raw storage for T[n], no T objects exist
allocator_traits::construct -> create a T object inside that storage
use *p and p[i]    -> only while the object is alive
allocator_traits::destroy   -> run ~T()
deallocate         -> release raw storage only
```

`std::allocator::allocate` does not call constructors; `std::allocator::deallocate` does not call destructors. The two `std::string` objects must be destroyed before `deallocate` frees their storage block, otherwise their heap buffers leak.

## 3. Recite

### `std::allocator<T>` interface in C++20 and later

| Member or trait | Status | Meaning or replacement |
|---|---|---|
| `value_type` | Current | `T` |
| `size_type` | Current | `std::size_t` |
| `difference_type` | Current | `std::ptrdiff_t` |
| `allocate(n)` | Current | Returns raw storage for `T[n]`; no elements are constructed; throws on failure; `n == 0` return value is unspecified |
| `allocate_at_least(n)` | Current since C++23 | Returns `std::allocation_result<T*>` with pointer and count at least `n`; still no elements are constructed |
| `deallocate(p, n)` | Current | Releases storage from `allocate`; `p` must be valid and `n` must match; does not throw |
| `pointer`, `const_pointer`, `reference`, `const_reference` | Deprecated C++17, removed C++20 | Use `std::allocator_traits<A>::pointer` and friends, which default to `T*`, `const T*`, `T&`, `const T&` |
| `rebind<U>::other` | Deprecated C++17, removed C++20 | Use `std::allocator_traits<A>::rebind_alloc<U>`; for `std::allocator<T>` this is `std::allocator<U>` |
| `construct`, `destroy` | Removed C++20 | Use `std::allocator_traits<A>::construct` / `destroy` or C++20 `std::construct_at` / `std::destroy_at` |
| `address`, `max_size` | Removed C++20 | Use `std::to_address` (C++20) and `std::allocator_traits<A>::max_size` |
| `allocator<void>` specialization | Deprecated C++17, removed C++20 | Do not use; keep the element type or use `std::allocator<std::byte>` for raw bytes |
| `propagate_on_container_move_assignment` | Current | `std::true_type` for `std::allocator`; moving a container can transfer the allocator and steal its buffer |
| `is_always_equal` member of `std::allocator` | Deprecated C++23, removed C++26 | Use `std::allocator_traits<A>::is_always_equal`, whose value is `true` for `std::allocator` |
| Non-member `operator==` and `operator!=` | Removed C++20 | Do not rely on direct comparison in portable C++20; use `allocator_traits<A>::is_always_equal` |

### `std::allocator_traits` bridge

| Task | Use |
|---|---|
| Allocate raw storage | `Traits::allocate(a, n)` |
| Construct an element | `Traits::construct(a, p, args...)` or `std::construct_at(p, args...)` |
| Destroy an element | `Traits::destroy(a, p)` or `std::destroy_at(p)` |
| Deallocate raw storage | `Traits::deallocate(a, p, n)` |
| Rebind to another element type | `typename Traits::rebind_alloc<U>` |
| Get pointer and size aliases | `typename Traits::pointer`, `const_pointer`, `size_type`, `difference_type` |
| Get maximum size | `Traits::max_size(a)` |
| Check allocator properties | `Traits::is_always_equal::value`, `Traits::propagate_on_container_copy_assignment::value`, `Traits::propagate_on_container_move_assignment::value`, `Traits::propagate_on_container_swap::value` |
| Choose allocator for a copy | `Traits::select_on_container_copy_construction(a)` |

For `A = std::allocator<T>`, `Traits::pointer` is `T*`, `Traits::is_always_equal::value` is `true`, and `Traits::propagate_on_container_move_assignment::value` is `true`.

### Stateless default allocator

- All `std::allocator<T>` instances compare equal and can deallocate storage allocated by any other instance of the same type.
- `std::allocator` has no per-instance state: two `std::allocator<int>` objects cannot represent two different memory pools.
- Containers store the allocator as a base or member; with an empty stateless allocator, the empty-base optimization avoids adding storage, which is why `sizeof(std::vector<int>)` is typically 24 bytes on 64-bit libstdc++ (three pointers, no allocator payload).
- Standard containers use `std::allocator<T>` by default: `std::vector<int>` means `std::vector<int, std::allocator<int>>`.
- For stateful allocation, use `std::pmr::polymorphic_allocator<T>` over a `std::pmr::memory_resource`, or write a custom allocator that satisfies the `Allocator` Named Requirement (`A-advanced-allocator-001.md`).

## 4. Traps

Each snippet is a fragment unless marked complete: wrap it in a function and add the headers it uses. Do not just read these; compile them and observe.

### Trap 1 — `deallocate` does not destroy objects

Complete file:

```cpp
#include <memory>
#include <string>

int main() {
    std::allocator<std::string> a;
    std::string* p = a.allocate(1);
    std::allocator_traits<std::allocator<std::string>>::construct(
        a, p, "a long string that escapes small-string optimization 1234567890");
    a.deallocate(p, 1);   // forgot destroy: the string's heap buffer leaks
}
```

```bash
g++ -std=c++20 -g -fsanitize=address -fno-omit-frame-pointer \
    leak_allocator.cpp -o leak_allocator
./leak_allocator
```

ASan reports:

```text
SUMMARY: AddressSanitizer: 64 byte(s) leaked in 1 allocation(s).
```

**Why:** `deallocate` only releases the raw storage block; it never runs destructors. The `std::string` object in that block owns a separate heap buffer, so skipping `destroy` leaks it. Fix by calling `std::allocator_traits<...>::destroy(a, p)` (or `std::destroy_at(p)`) before `deallocate`. For short strings, small-string optimization may hide the leak.

### Trap 2 — C++20 removed the old `std::allocator` convenience members

```cpp
#include <memory>

int main() {
    std::allocator<int> a;
    int* p = a.allocate(1);
    a.construct(p, 7);          // error in C++20: no member construct
    a.destroy(p);               // error in C++20: no member destroy
    using Ptr = std::allocator<int>::pointer;  // error in C++20
    using Rebound = std::allocator<int>::rebind<long>::other; // error in C++20
    std::allocator<void> v;     // error in C++20: void specialization removed
}
```

```bash
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror old_std.cpp -o old_std
```

The compiler reports errors such as `class std::allocator<int> has no member named construct` and `has no member named destroy`.

**Why:** C++20 removed `construct`, `destroy`, `address`, `max_size`, the old `pointer`/`reference` typedefs, `rebind`, the `void` specialization, and the comparison operators from `std::allocator`. Use the `std::allocator_traits` interface or `std::construct_at` / `std::destroy_at` / `std::to_address`; use `std::allocator_traits<A>::rebind_alloc<U>` and `allocator_traits<...>::is_always_equal`.

### Trap 3 — `allocate(0)` does not promise a null pointer

```cpp
std::allocator<int> a;
int* p = a.allocate(0);
std::cout << "nonzero=" << (p != nullptr ? "yes" : "no") << '\n';
a.deallocate(p, 0);   // must match the allocate call
```

On libstdc++ this prints:

```text
nonzero=yes
```

**Why:** the value returned by `allocate(0)` is unspecified; it may be null or a non-null pointer, and there are still zero elements in the returned storage. Do not use `p != nullptr` as an emptiness test and do not dereference it. Keep the nullability-neutral rule: allocate zero, do not construct, deallocate with the same `p` and `n == 0`.

### Trap 4 — expecting `std::allocator` to carry state

```cpp
std::allocator<int> a;
std::allocator<int> b;
static_assert(std::allocator_traits<std::allocator<int>>::is_always_equal::value);
static_assert(std::allocator_traits<std::allocator<int>>::propagate_on_container_move_assignment::value);

std::allocator<int> pool_a = a;
std::allocator<int> pool_b = b;
// There is no way to make pool_a and pool_b refer to different resources:
// both are std::allocator<int> and always compare equal.
```

**Why:** `std::allocator` is stateless by design; all instances are interchangeable and cannot enforce a per-container limit, pool, arena, or tracking policy. If two allocator instances must carry different resources or counters, use a stateful allocator (`A-advanced-allocator-001.md`) or `std::pmr::polymorphic_allocator` with a distinct `memory_resource`.

## 5. Misc

### Use `std::allocator` through containers, not raw calls

- Ordinary code should not call `allocate`/`deallocate` directly; `std::vector`, `std::string`, and other allocator-aware containers already handle construction, destruction, reallocation, and exception rollback.
- Pass a custom allocator to a container only when you need a custom policy: `std::vector<T, MyAlloc<T>>` or `std::pmr::vector<T>` with a memory resource.
- When implementing low-level storage code, wrap raw allocations in an RAII guard with a custom deleter or build on `std::vector`/`std::unique_ptr`, so exceptions cannot leak storage.

### Lifecycle and alignment rules

- `allocate(n)` returns storage for an array of `n` `T` objects but starts no `T` lifetimes; construct elements before reading or writing their values as objects.
- Destroy all constructed elements with `allocator_traits::destroy` before `deallocate`; destroy in reverse order of construction when objects depend on one another.
- `n == 0` is allowed; the returned pointer is unspecified and must not be dereferenced. Pass the same `n` to `deallocate`.
- `std::allocator<T>::allocate` returns storage aligned for `T`, including over-aligned types; a hand-written `::operator new(n * sizeof(T))` may return only default alignment.
- Deallocation must not throw; `std::allocator<T>::deallocate` is `noexcept`.
- The `std::allocator` type is stateless and complete even when `T` is incomplete (allocator completeness requirements since C++17).

### Relationship to the Allocator Named Requirement

- `std::allocator<T>` is a model implementation of the `Allocator` Named Requirement, but the two are not synonyms: the Named Requirement is the contract, while `std::allocator` is the default concrete policy type.
- Write generic code against `std::allocator_traits<A>` and the `Allocator` requirements, not specifically against `std::allocator`.
- `std::allocator` is required to be `is_always_equal`; custom allocators may be stateful and unequal. See `A-advanced-allocator-001.md` for the full custom-allocator workflow and traps.
- `std::pmr::polymorphic_allocator<T>` is another model of the requirement; use it when the resource must be selected at runtime or shared between containers.
- C++23 adds `allocate_at_least(n)` for containers that can benefit from spare capacity; it still returns raw storage and does not construct elements.

### Assessment

Review means re-performing these, not re-reading the card.

- [ ] From an empty file, implement the numbered spec in section 2 without looking; compile with `-std=c++20 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined`; output matches the five lines.
- [ ] List the current members of `std::allocator<T>` and the members removed in C++20, with the `std::allocator_traits` replacement for each removed member.
- [ ] Explain the difference between `allocate`, `allocator_traits::construct`, `allocator_traits::destroy`, and `deallocate`; reproduce Trap 1 under ASan and fix the leak with `destroy_at` or `allocator_traits::destroy`.
- [ ] Reproduce Trap 2 with `-std=c++20 -Werror`; rewrite the code using `allocator_traits`, `std::construct_at`, `std::destroy_at`, and `std::to_address`.
- [ ] Reproduce Trap 3; explain why `allocate(0)` cannot be used as an emptiness test and why `deallocate(p, 0)` still matters.
- [ ] Explain why `std::allocator<int>` has no per-instance state, what `is_always_equal` and `propagate_on_container_move_assignment` are for it, and how empty-base optimization affects `std::vector<int>`.
- [ ] Compare `std::allocator<T>`, `std::pmr::polymorphic_allocator<T>`, and a custom stateful allocator for three scenarios: default containers, runtime-selected memory resource, and per-pool tracking.
- [ ] Write a raw-storage helper that allocates `n` strings with `std::allocator_traits`, constructs them, handles a constructor exception by destroying the already-constructed elements and deallocating, and then destroys and deallocates normally.
- [ ] Explain why generic library code should be written against `std::allocator_traits<A>` rather than calling `A::construct` or `A::pointer` directly.
- [ ] 10-minute closed-book: allocate raw storage for two `int`s with `std::allocator<int>`, construct them with `std::allocator_traits`, print them, destroy them, and deallocate the block.
