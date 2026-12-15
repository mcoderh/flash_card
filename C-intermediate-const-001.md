---
axis: C
scenario: const-correctness
syntax: const
difficulty: intermediate
status: draft
last_reviewed: 2026-12-15
---

# C — `const` (const-correctness)

**Axis C — Judge.** Prerequisite: `B-intermediate-auto-001.md` for top-level vs low-level const deduction, basic references, pointers, and classes. Scope: const objects, pointer/reference placement, const member functions, `mutable`, const overloads, `const_cast`, `std::as_const`, and deciding between `const` and `constexpr`. **Out of scope:** `volatile` (separate card), full `constexpr` evaluation rules, `consteval`/`constinit`, template metaprogramming, and internal linkage rules.

## 1. Define

`const` is a cv-qualifier that makes an object non-modifiable through the access path it qualifies: on an object it creates a const object, on a pointer it can qualify the pointee (`const T*`) or the pointer itself (`T* const`), on a reference it produces a reference to const that can bind temporaries, and on a member function it makes the implicit object parameter `const Class*`; `const` is not the same as `constexpr`, and `const_cast` may remove it only when the underlying object was not originally const.

## 2. Implement

Write a program that:

1. creates a const object `ci` and three pointer forms (`const int*`, `int* const`, `const int* const`), verifying each type with `std::is_same_v`;
2. binds a `const int&` to a non-const `int`, modifies the referenced object through `const_cast` safely, and checks the result;
3. defines `Box` with a const and a non-const `get()` overload plus a `mutable` read counter, and exercises both overloads and `std::as_const`;
4. shows that a runtime-initialized `const int` cannot be used as an array bound while a `constexpr int` can;
5. prints the observations.

Reference implementation (write your own first):

```bash
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror \
    -fsanitize=address,undefined const_probe.cpp -o const_probe
./const_probe
```

```cpp
// const_probe.cpp
#include <array>
#include <cassert>
#include <iostream>
#include <type_traits>
#include <utility>

struct Box {
    int value = 0;
    mutable int reads = 0;

    int get() const { ++reads; return value; }
    int& get() { return value; }
};

int main() {
    int mutable_value = 5;
    const int ci = 42;

    static_assert(std::is_const_v<decltype(ci)>);
    static_assert(std::is_same_v<decltype(ci), const int>);

    const int* pc = &ci;
    int* const cp = &mutable_value;
    const int* const cpc = &ci;

    static_assert(std::is_same_v<decltype(pc), const int*>);
    static_assert(std::is_same_v<decltype(cp), int* const>);
    static_assert(std::is_same_v<decltype(cpc), const int* const>);
    assert(*pc == 42);
    *cp = 6;
    assert(mutable_value == 6);
    assert(*cpc == 42);
    std::cout << "pointer_types=yes\n";

    const int& cref = mutable_value;
    const_cast<int&>(cref) = 7;   // safe: mutable_value was not defined const
    assert(mutable_value == 7);
    std::cout << "const_cast_safe=yes\n";

    Box box{10};
    const Box cbox{20};
    box.get() = 11;               // non-const overload returns int&
    assert(box.value == 11);
    assert(cbox.get() == 20);     // const overload
    assert(cbox.reads == 1);      // mutable member changed through const object
    const Box& box_ref = std::as_const(box);
    static_assert(std::is_same_v<decltype(box_ref), const Box&>);
    assert(&box_ref == &box);
    assert(box_ref.get() == 11);  // calls const overload
    assert(box.reads == 1);
    std::cout << "const_overload=yes\n";
    std::cout << "mutable_reads=" << cbox.reads + box.reads << '\n';

    int runtime = 3;
    const int bound = runtime;    // const, not a constant expression
    (void)bound;
    constexpr int compile_bound = 3;
    std::array<int, compile_bound> arr{};
    static_assert(arr.size() == 3);
    std::cout << "constexpr_array_size=" << arr.size() << '\n';
}
```

Expected output:

```text
pointer_types=yes
const_cast_safe=yes
const_overload=yes
mutable_reads=2
constexpr_array_size=3
```

The `get()` pair illustrates the core overload rule: on a non-const object, `int& get()` wins; on a const object or through a `const Box&` (such as `std::as_const(box)`), only `int get() const` is viable, and its `mutable reads` side effect is legal.

## 3. Recite

### Declaration map

| Declaration | Type of the declared name | What is const |
|---|---|---|
| `const int x = 1;` | `const int` | `x` itself (top-level const) |
| `int const x = 1;` | `const int` | Same type; east/west `const` are equivalent |
| `const int* p;` | pointer to `const int` | Pointee cannot be modified through `p`; `p` can be reassigned |
| `int* const p = &x;` | const pointer to `int` | Pointer cannot be reassigned; pointee can be modified through `p` |
| `const int* const p = &x;` | const pointer to `const int` | Neither pointer nor pointee can be modified through `p` |
| `const int& r = x;` | reference to `const int` | Cannot modify `x` through `r`; can bind rvalues/temporaries |
| `int* const* pp;` | pointer to const pointer to int | Inner pointer is const; outer pointer is not |
| `int const* const* pp;` | pointer to const pointer to const int | Both levels const |

Read pointer declarations from right to left: `const int* p` means “`p` is a pointer to a `const int`”; `int* const p` means “`p` is a const pointer to `int`.”

### Const member functions and mutable

| Feature | Rule |
|---|---|
| `ReturnType f() const` | The implicit object parameter is `const Class*`; non-mutable members cannot be modified and non-const member functions cannot be called |
| Calling on const object | Only `const` member functions are viable; non-const overloads are not |
| Calling on non-const object | Non-const overload is preferred when both exist; const overload remains viable |
| `mutable` member | Can be modified even in a `const` member function or through a const object; used for caches, counters, and mutexes |
| `mutable` caveat | It changes logical constness, not actual constness; callers and threads must still respect invariants |
| Returning from `const` method | Returning `const T&` prevents modification through the result; returning `T` by value is unaffected |
| `std::as_const(obj)` (C++17) | Returns `const T&`; forces the const overload without copying `obj` |
| Pointer member in const method | The pointer member is `T* const`; the pointee is modifiable unless the member type is `const T*` |
| `const` member + `volatile` object | A `const` member function is not callable on a `volatile` object unless declared `const volatile`; see the volatile card |

### `const` vs `constexpr`

| Question | `const` | `constexpr` |
|---|---|---|
| Object cannot be modified through this name | Yes | Yes; `constexpr` object is also const |
| Initialization may use runtime values | Yes (`const int x = f();`) | No; must be constant-initializable (for an object declaration) |
| Usable as template argument or array bound | Only if initialized by a constant expression | Yes |
| Can qualify a member function for compile-time evaluation | No; `const` member functions only restrict modification | Yes; `constexpr` member functions can be evaluated at compile time when inputs/context allow |
| Local value with no modification | Prefer `const` if runtime, `constexpr` if compile-time | Prefer `constexpr` when the value is known at compile time |
| Top-level const on object | Explicit | Implied |

### Const-correctness decisions

| Situation | Prefer | Why |
|---|---|---|
| Read-only parameter | `const T&` (or a view such as `std::span<const T>`) | Avoids copies and allows temporaries; const documents the contract |
| Small trivially copyable value parameter | `T` by value | Top-level `const` on a by-value parameter is ignored in the function type and can confuse readers |
| Member function that only observes state | `const` member function | Makes the type usable through const references/objects; enables const overloads |
| Cache/counter/mutex in a const query | `mutable` member | Preserves logical constness without `const_cast` |
| Pointer to data that should not change | `const T*` | Protects the pointee, not the pointer binding |
| Return an owning object by value | Return `T`, not `const T` | Top-level const on class return values can inhibit moves and assignments |
| Need a const view of a mutable object | `std::as_const(obj)` | Picks const overloads without copying or const_cast |
| Cannot change a const pointer to a legacy non-const API | Avoid `const_cast`; fix the API or copy data | Casting away const is UB if the object was originally const |
| Const object shared by threads | Add synchronization separately | `const` prevents writes through that path, but does not make reads race-free for mutable members |

## 4. Traps

Each snippet is a fragment unless marked complete: wrap it in a function and add the headers it uses. Do not just read these; compile them and observe.

### Trap 1 — `const_cast` modifying an originally const object is undefined behavior

Complete file:

```cpp
#include <iostream>

const int ci = 42;

int main() {
    int& r = const_cast<int&>(ci);
    r = 7;
    std::cout << ci << ' ' << r << '\n';
}
```

```bash
g++ -std=c++20 -g -fsanitize=address,undefined \
    const_cast_ub.cpp -o const_cast_ub
./const_cast_ub
```

ASan reports a **SEGV on a write** because `ci` is placed in read-only storage in this build. A local `const int` might sometimes appear to work, but writing through a cast that removes const from an object defined `const` is always undefined behavior; the compiler is allowed to assume `ci == 42` and fold reads to `42`.

**Why:** `const_cast` only removes cv-qualification from an access path. It is valid to use it when the underlying object was not defined const (as in the probe's `mutable_value`), such as adapting a legacy API that takes `T*` while the caller owns a mutable object. It is never valid to modify an object defined `const`; use a copy, change the object's definition to mutable, or fix the API instead.

### Trap 2 — `std::move` on a const object copies instead of moving

Complete file:

```cpp
#include <iostream>
#include <utility>

struct MoveProbe {
    static inline int copies = 0;
    static inline int moves = 0;
    MoveProbe() = default;
    MoveProbe(const MoveProbe&) { ++copies; }
    MoveProbe(MoveProbe&&) noexcept { ++moves; }
};

int main() {
    const MoveProbe a;
    MoveProbe b = std::move(a);
    (void)b;
    std::cout << "copies=" << MoveProbe::copies
              << " moves=" << MoveProbe::moves << '\n';
}
```

Output:

```text
copies=1 moves=0
```

**Why:** `std::move(a)` is a cast to `const MoveProbe&&` when `a` is const; the move constructor takes `MoveProbe&&`, which cannot bind to `const MoveProbe&&`, so overload resolution selects the copy constructor (`const MoveProbe&`). The same effect makes returning `const T` by value a pessimization for class types. Keep movable objects non-const unless you actually want a copy; return `T`, not `const T`, from factory functions.

### Trap 3 — `const` on a class is shallow through pointer and reference members

```cpp
struct Buffer {
    int* data;
    int value;

    void mutate() const {
        *data = 1;   // allowed: data is int* const, pointee is not const
        value = 2;   // error: value is const inside a const member function
    }
};
```

**Why:** a `const` object or member function applies const to the member objects themselves; a pointer member becomes `int* const` (the pointer cannot change), but the pointed-to `int` is not const. A `const` member function can still mutate state reachable through pointer/reference members. Use `const int* data` (or value semantics) for deep const access, avoid exposing mutable internals, and document logical constness. `const` is not automatically transitive through pointers.

### Trap 4 — top-level `const` is ignored in function types and cannot overload

```cpp
#include <type_traits>

void take(const int) {}
void take(int) {}   // error: redefinition of 'void take(int)'

static_assert(std::is_same_v<void(const int), void(int)>);
int main() {}
```

**Why:** top-level cv-qualifiers on by-value parameter types are dropped when forming the function type, so `void(const int)` and `void(int)` are the same function type and cannot both be defined. The same applies to top-level const on return types by value in function types: it is not part of the signature or overload resolution. Put top-level `const` on local variables and objects where it protects values; put const in the pointee/reference type (`const T*`, `const T&`) where it is part of the API contract.

### Trap 5 — `const` does not imply `constexpr`

```cpp
#include <array>

int runtime_value = 3;
const int bound = runtime_value;   // const, but not a constant expression
// std::array<int, bound> bad{};   // error: bound is not a constant expression

constexpr int compile_bound = 3;
std::array<int, compile_bound> good{};
static_assert(good.size() == 3);
```

**Why:** `const` means the value cannot be modified through that name; it does not require the initializer to be evaluated at compile time. `constexpr` requires constant initialization and makes the value usable in constant expressions such as array bounds and template arguments. Use `constexpr` for compile-time constants and `const` for runtime read-only values; `const int x = 3;` can also be used in constant expressions when its initializer is itself a constant expression.

## 5. Misc

### Const and templates/deduction

- `auto` and by-value template deduction drop top-level `const`; `auto&`, `const auto&`, and pointer-to-const forms preserve low-level const.
- `std::is_const_v<T>` detects top-level const on a type; `std::remove_const_t<T>`, `std::add_const_t<T>`, and `std::as_const` manipulate/obtain const views.
- `const` on function parameters by value is ignored in the function type; const on a reference parameter is part of the referred type and API.
- `const` on a member function changes the type of `this` to `const Class*`, which is why const and non-const overloads are distinct and why `std::as_const` changes overload selection.
- `const` on a pointer is shallow; `const` on `std::vector` makes `operator[] const` return `const T&`, but `std::vector<const T>` is generally not a valid instantiation because container allocators require non-const object types.

### Const-correctness design rules

- Make member functions `const` when they do not change observable/logical state; this is the default for queries and enables const references everywhere.
- Use `mutable` only for logically invisible changes (cache, hit counter, mutex) and keep invariants consistent across const and non-const calls.
- Avoid `const_cast` in new code; if you must interoperate with an old non-const API, require that the underlying object is not defined const and document it.
- Return owning objects by value as `T`, not `const T`; a const return value blocks moves and is usually a pessimization.
- Mark locals `const`/`constexpr` where they never change; prefer `constexpr` when the value is known at compile time.
- `const` is not a thread-safety annotation: a const member function with mutable state or shared referenced data still needs synchronization.
- When a type has both const and non-const accessors, const correctness compounds: non-const object can call either; const object only const; `std::as_const` selects const explicitly.

### Assessment

Review means re-performing these, not re-reading the card.

- [ ] From an empty file, implement the numbered spec in section 2 without looking; compile with `-std=c++20 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined`; output matches the five lines.
- [ ] Draw the types of `const int*`, `int* const`, `const int* const`, `const int&`, and `int const* const*`; explain which parts are const.
- [ ] Reproduce Trap 1 with a namespace-scope const and ASan; explain why modifying an originally const object through `const_cast` is UB even if a local test appears to work.
- [ ] Reproduce Trap 2; explain `std::move` on a const object and fix a factory that returns `const T` by value.
- [ ] Reproduce Trap 3; fix a shallow const pointer member so const access cannot mutate the pointee.
- [ ] Reproduce Trap 4; explain top-level const in function types and rewrite an overload attempt using const references or different parameter types.
- [ ] Reproduce Trap 5; list three cases where `const` is insufficient and `constexpr` is required, and three cases where `const` is the right choice.
- [ ] Explain `mutable`, const member overloads, and `std::as_const`; write a class with both overloads and verify which one is called.
- [ ] Given five API declarations, mark each as correct or incorrect const-correctness and propose the fix.
- [ ] 10-minute closed-book: write a small class with const/non-const accessors, a mutable cache, and a read-only function taking `const T&`; verify object constness and overload selection with `static_assert`.
