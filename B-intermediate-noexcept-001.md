---
axis: B
scenario: exception-specification
syntax: noexcept
difficulty: intermediate
status: draft
last_reviewed: 2026-12-15
---

# B — `noexcept` (exception specification)

**Axis B — Diagnose.** Prerequisite: exceptions, functions, templates, and move semantics. Scope: the `noexcept` specifier and operator, conditional exception specifications, `noexcept` as part of function types since C++17, implicit destructor specifications, `std::move_if_noexcept` and container reallocation, and diagnosing termination and performance traps. **Out of scope:** exception-safety guarantees in full, dynamic exception specifications (`throw(...)`), coroutines, and implementation details of `std::terminate` beyond the default behavior.

## 1. Define

`noexcept` is both a function exception specification (`f() noexcept`, equivalent to `f() noexcept(true)`) and a compile-time operator (`noexcept(expr)`), where the specifier is a promise that no exception will escape the function — if one does, `std::terminate` is called instead of normal stack unwinding — and the operator reports whether evaluating an unevaluated expression may throw, without evaluating it.

## 2. Implement

Write a program that:

1. defines `NoThrow` with a `noexcept` move constructor and move assignment, and `ThrowingMove` with a potentially throwing move constructor and move assignment;
2. verifies with `static_assert` that `NoThrow` is nothrow-move-constructible while `ThrowingMove` is not;
3. defines a conditional `noexcept` helper `move_out(T&)` whose specification is `std::is_nothrow_move_constructible_v<T>`, and checks both types with `noexcept(...)`;
4. proves that `noexcept(expr)` does not evaluate its operand using a counter;
5. checks that `std::move_if_noexcept` returns `const ThrowingMove&` for the throwing type and `NoThrow&&` for the nothrow type;
6. checks `std::is_nothrow_destructible_v` for a defaulted destructor and a `noexcept(false)` destructor;
7. prints the observations.

Reference implementation (write your own first):

```bash
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror \
    -fsanitize=address,undefined noexcept_probe.cpp -o noexcept_probe
./noexcept_probe
```

```cpp
// noexcept_probe.cpp
#include <cassert>
#include <iostream>
#include <type_traits>
#include <utility>

struct NoThrow {
    int value = 0;
    NoThrow() = default;
    explicit NoThrow(int v) : value(v) {}
    NoThrow(const NoThrow&) = default;
    NoThrow(NoThrow&& other) noexcept : value(other.value) {}
    NoThrow& operator=(const NoThrow&) = default;
    NoThrow& operator=(NoThrow&& other) noexcept {
        value = other.value;
        return *this;
    }
};

struct ThrowingMove {
    int value = 0;
    ThrowingMove() = default;
    explicit ThrowingMove(int v) : value(v) {}
    ThrowingMove(const ThrowingMove&) = default;
    ThrowingMove(ThrowingMove&& other) noexcept(false) : value(other.value) {}
    ThrowingMove& operator=(const ThrowingMove&) = default;
    ThrowingMove& operator=(ThrowingMove&& other) noexcept(false) {
        value = other.value;
        return *this;
    }
};

template <class T>
T move_out(T& x) noexcept(std::is_nothrow_move_constructible_v<T>) {
    return std::move(x);
}

int bump(int& x) noexcept { return ++x; }

int main() {
    static_assert(std::is_nothrow_move_constructible_v<NoThrow>);
    static_assert(!std::is_nothrow_move_constructible_v<ThrowingMove>);
    static_assert(noexcept(NoThrow(std::declval<NoThrow&&>())));
    static_assert(!noexcept(ThrowingMove(std::declval<ThrowingMove&&>())));

    NoThrow n{1};
    ThrowingMove t{2};
    static_assert(noexcept(move_out(n)));
    static_assert(!noexcept(move_out(t)));
    assert(move_out(n).value == 1);
    assert(move_out(t).value == 2);

    int calls = 0;
    static_assert(noexcept(bump(calls)));
    assert(calls == 0);  // noexcept does not evaluate its operand
    assert(bump(calls) == 1 && calls == 1);

    using ThrowRef = decltype(std::move_if_noexcept(std::declval<ThrowingMove&>()));
    using NoThrowRef = decltype(std::move_if_noexcept(std::declval<NoThrow&>()));
    static_assert(std::is_same_v<ThrowRef, const ThrowingMove&>);
    static_assert(std::is_same_v<NoThrowRef, NoThrow&&>);

    struct SafeDtor { ~SafeDtor() = default; };
    struct RiskyDtor { ~RiskyDtor() noexcept(false) {} };
    static_assert(std::is_nothrow_destructible_v<SafeDtor>);
    static_assert(!std::is_nothrow_destructible_v<RiskyDtor>);

    std::cout << "nothrow_move=yes\n";
    std::cout << "throwing_move_noexcept=no\n";
    std::cout << "conditional_noexcept="
              << (noexcept(move_out(n)) ? "yes" : "no") << '\n';
    std::cout << "noexcept_operand_not_evaluated=yes\n";
    std::cout << "move_if_noexcept_throw="
              << (std::is_same_v<ThrowRef, const ThrowingMove&> ? "const&" : "other") << '\n';
    std::cout << "move_if_noexcept_nothrow="
              << (std::is_same_v<NoThrowRef, NoThrow&&> ? "&&" : "other") << '\n';
    std::cout << "nothrow_destructor=yes\n";
}
```

Expected output (GCC 15.2, libstdc++):

```text
nothrow_move=yes
throwing_move_noexcept=no
conditional_noexcept=yes
noexcept_operand_not_evaluated=yes
move_if_noexcept_throw=const&
move_if_noexcept_nothrow=&&
nothrow_destructor=yes
```

The two `move_if_noexcept` checks are the bridge to containers: when a move constructor may throw and a copy constructor exists, `std::move_if_noexcept(x)` returns `const T&`; when moving is nothrow, it returns `T&&`.

## 3. Recite

### Forms of `noexcept`

| Form | Meaning | Example |
|---|---|---|
| `f() noexcept` | Non-throwing promise; same as `noexcept(true)`; escaping exception calls `std::terminate` | `void f() noexcept;` |
| `f() noexcept(false)` | Potentially throwing; at least as weak as the default for user-defined functions | `~Bad() noexcept(false);` |
| `f() noexcept(cond)` | Conditional specification; `cond` is a compile-time bool | `void swap(T& a, T& b) noexcept(std::is_nothrow_swappable_v<T>);` |
| `noexcept(expr)` | Operator; compile-time bool for whether `expr` may throw; operand is unevaluated | `static_assert(noexcept(T(std::declval<T&&>())));` |
| `void (*p)() noexcept` | Pointer to a non-throwing function; part of the function type since C++17 | `using Fn = void(*)() noexcept;` |
| `std::move_if_noexcept(x)` | Returns `const T&` when moving may throw and copying is available, otherwise `T&&` | container reallocation |
| `throw()` (legacy) | Pre-C++17 dynamic specification; use `noexcept` in new code | `void f() throw();` |

### Default exception specifications

| Declaration | Exception specification |
|---|---|
| Ordinary user-defined function without a specifier | Potentially throwing (`noexcept(false)`) |
| User-defined function with `noexcept` | Non-throwing (`noexcept(true)`) |
| Implicitly-declared or `= default` copy/move constructor or assignment | `noexcept(true)` if every member/base operation is nothrow, otherwise `noexcept(false)` |
| User-provided copy/move constructor or assignment without `noexcept` | Potentially throwing — write `noexcept` explicitly when safe |
| User-declared destructor without a specifier | Implicitly `noexcept(true)` unless a member/base destructor is potentially throwing |
| Lambda call operator without `noexcept` | Potentially throwing; add `noexcept` after the parameter list when safe |
| Function declared `noexcept` that throws internally | Compiles as a promise; if the exception escapes the body, `std::terminate` runs |

### `noexcept` and type traits

| Question | Trait or expression |
|---|---|
| Can `T` be moved without throwing? | `std::is_nothrow_move_constructible_v<T>` |
| Can `T` be copied without throwing? | `std::is_nothrow_copy_constructible_v<T>` |
| Are moves/assignments non-throwing? | `std::is_nothrow_move_constructible_v`, `std::is_nothrow_move_assignable_v` |
| Is swapping `T` non-throwing? | `std::is_nothrow_swappable_v<T>` |
| Is destruction non-throwing? | `std::is_nothrow_destructible_v<T>` |
| Is `f(args...)` non-throwing? | `noexcept(f(std::declval<Args>()...))` |
| Does a generic wrapper need conditional `noexcept`? | `noexcept(noexcept(std::forward<F>(f)(std::forward<Args>(args)...)))` |

Traits such as `std::is_nothrow_move_constructible_v<T>` are built on the same information as `noexcept(T(std::declval<T&&>()))`; `noexcept` is not checked at runtime and does not mean the function body was proven safe by the compiler.

### When to mark `noexcept`

- Mark move constructors and move assignment operators `noexcept` when they truly cannot throw — containers and generic code use this for `std::move_if_noexcept`, buffer stealing, and strong exception guarantees.
- Mark swap operations `noexcept` when swapping elements is nothrow; containers query `std::is_nothrow_swappable`.
- Leave destructors non-throwing (the default for well-behaved members); never let an exception escape a destructor.
- Use conditional `noexcept` in generic wrappers instead of promising more than the wrapped operation guarantees.
- Do not mark operations `noexcept` if they allocate, do I/O, call user-provided callbacks, or call virtual functions that may throw; a wrong promise turns a catchable exception into termination.
- Remember that `noexcept` affects overload resolution and function-pointer conversions in C++17+; it is part of the API surface, not just documentation.

## 4. Traps

Each snippet is a fragment unless marked complete: wrap it in a function and add the headers it uses. Do not just read these; compile them and observe.

### Trap 1 — an exception escaping a `noexcept` function calls `std::terminate`

Complete file:

```cpp
#include <iostream>
#include <stdexcept>

void bad() noexcept {
    throw std::runtime_error("boom");
}

int main() {
    try {
        bad();
    } catch (...) {
        std::cout << "caught\n";
    }
}
```

Compile and run without turning `-Wterminate` into an error:

```bash
g++ -std=c++20 -g -fsanitize=address,undefined \
    noexcept_terminate.cpp -o noexcept_terminate
./noexcept_terminate
```

The program aborts with:

```text
terminate called after throwing an instance of 'std::runtime_error'
  what():  boom
Aborted
```

The `catch (...)` block never runs.

**Why:** `noexcept` does not catch exceptions; it promises none will leave the function. If one does, the runtime calls `std::terminate` immediately, before normal stack unwinding can reach the caller's catch handler. GCC warns with `-Wterminate`, and with `-Werror` this becomes a compile error; the warning is helpful, not a guarantee for indirect calls. Catch exceptions inside the `noexcept` function if you must handle them there.

### Trap 2 — the compiler does not prove a `noexcept` promise

```cpp
void may_throw() { throw 1; }

void bad_wrapper() noexcept { may_throw(); }
void good_wrapper() noexcept(noexcept(may_throw())) { may_throw(); }

static_assert(noexcept(bad_wrapper()));
static_assert(!noexcept(good_wrapper()));
```

**Why:** `bad_wrapper` compiles even though `may_throw` can throw; if the exception escapes `bad_wrapper`, `std::terminate` runs. `good_wrapper` uses the conditional form `noexcept(noexcept(expr))`: its specification is `noexcept(false)` because `noexcept(may_throw())` is `false`. In generic code, derive `noexcept` from the actual operations you call instead of asserting `noexcept` unconditionally. Direct `throw` statements may trigger `-Wterminate`; calls to throwing functions may not.

### Trap 3 — missing `noexcept` on a move constructor makes `std::vector` copy

Complete file:

```cpp
#include <iostream>
#include <utility>
#include <vector>

struct Tracked {
    static inline int copies = 0;
    static inline int moves = 0;
    int value;
    explicit Tracked(int v = 0) : value(v) {}
    Tracked(const Tracked& other) : value(other.value) { ++copies; }
    Tracked(Tracked&& other) noexcept(false) : value(other.value) { ++moves; }
};

int main() {
    std::vector<Tracked> v;
    v.reserve(1);
    v.emplace_back(1);
    v.emplace_back(2);
    std::cout << "copies=" << Tracked::copies << " moves=" << Tracked::moves << '\n';
}
```

Compile and run:

```bash
g++ -std=c++20 -g -fsanitize=address,undefined \
    noexcept_vector.cpp -o noexcept_vector
./noexcept_vector
```

Output on libstdc++:

```text
copies=1 moves=0
```

Change `Tracked(Tracked&&) noexcept(false)` to `Tracked(Tracked&&) noexcept`, and the output becomes `copies=0 moves=1`.

**Why:** during reallocation, `std::vector` uses `std::move_if_noexcept` to preserve the strong exception-safety guarantee when a move constructor is potentially throwing and a copy constructor is available. A throwing move makes the container copy the old elements; a `noexcept` move lets it move them and is typically faster. Mark a move constructor `noexcept` only if it truly cannot throw, and then recheck `std::is_nothrow_move_constructible_v<T>`.

### Trap 4 — `noexcept(expr)` is a compile-time, unevaluated check

```cpp
int calls = 0;
auto f = [&]() { ++calls; return 1; };          // potentially throwing
auto g = [&]() noexcept { ++calls; return 2; }; // non-throwing promise

static_assert(!noexcept(f()));
static_assert(noexcept(g()));
assert(calls == 0);   // neither noexcept(f()) nor noexcept(g()) evaluated the lambda
assert(f() == 1 && calls == 1);
```

**Why:** `noexcept(expr)` asks at compile time whether `expr` has an empty set of potential exceptions; it does not execute `expr`, does not catch anything, and does not inspect the body for `throw`. A lambda or function without a `noexcept` specifier is potentially throwing even if its body never throws. Do not use `noexcept(expr)` as a runtime guard; use `try`/`catch` or fix the function's specification.

### Trap 5 — destructors are implicitly `noexcept` and must not throw

Complete file:

```cpp
#include <iostream>
#include <stdexcept>

struct BadDtor {
    ~BadDtor() {                 // implicitly noexcept(true)
        throw std::runtime_error("dtor");
    }
};

int main() {
    try {
        BadDtor b;
    } catch (...) {
        std::cout << "caught\n";
    }
}
```

Compile without `-Werror` so it links; GCC warns `‘throw’ will always call ‘terminate’ [-Wterminate]`. Running it prints:

```text
terminate called after throwing an instance of 'std::runtime_error'
  what():  dtor
Aborted
```

**Why:** a user-declared destructor without an exception specification is implicitly `noexcept(true)` unless a member or base destructor is potentially throwing. Throwing from a destructor therefore calls `std::terminate`; during stack unwinding it would abort even if the destructor were marked `noexcept(false)`, because two live exceptions cannot unwind simultaneously. Keep destructors non-throwing, use `noexcept(false)` only when a caller can safely handle it outside unwinding, and avoid throwing members in destructor-heavy types.

## 5. Misc

### `noexcept` in types and declarations

- Since C++17, the exception specification is part of the function type: `void(*)() noexcept` is a distinct type from `void(*)()`.
- A pointer/reference to a `noexcept` function can be implicitly converted to a pointer/reference to a potentially throwing function, but not the reverse.
- Redeclarations of the same function must use a compatible exception specification; a mismatch is a compile error.
- `noexcept` is not part of the function signature for name mangling/overload resolution in the same way as parameter types; do not design overloads that differ only by `noexcept`.
- `override` of a virtual function cannot be more throwing than the base declaration; a throwing destructor cannot override a non-throwing virtual destructor.
- A `noexcept` function may contain `try`/`catch` and handle exceptions internally; it only fails if an exception escapes its body.
- Lambdas put `noexcept` after the parameter list and optional specifiers: `[&]() mutable noexcept -> int { ... }`.

### Performance and ABI

- `noexcept` can let the compiler omit unwind tables and make move/swap-based algorithms faster, but the main reason to use it is semantic: enabling moves and strong guarantees.
- Wrongly marking an operation `noexcept` is not a speed optimization; it turns exceptions into `std::terminate`.
- `noexcept` does not make allocation, I/O, or callbacks non-throwing; wrap them in `try`/`catch` inside the function or leave the function potentially throwing.
- Moving a `noexcept` function into/out of a template parameter can change overload resolution and traits; use `static_assert` on `std::is_nothrow_*` to verify the public contract.
- The compiler may allocate storage for exceptions in non-`noexcept` functions; exceptions in `noexcept` functions call `std::terminate` through the runtime.

### Reading and testing `noexcept`

- Start with the function's actual operations: list every call/allocation/callback; if any can throw and you do not catch it locally, do not mark `noexcept`.
- Check the property at compile time with `noexcept(expr)` or `std::is_nothrow_*`; check the runtime behavior of a throwing path with a trap program and observe termination.
- Inspect containers' behavior with counters: compare a copyable type with a throwing move and with a `noexcept` move under `std::vector` reallocation.
- When moving a declaration to a header and definition to a `.cpp`, repeat the `noexcept` specification on both declarations; an exception-specification mismatch is ill-formed.
- For a wrapper, prefer `noexcept(noexcept(call))` or a trait-based condition over an unconditional `noexcept`; the wrapper then mirrors the wrapped operation.

### Assessment

Review means re-performing these, not re-reading the card.

- [ ] From an empty file, implement the numbered spec in section 2 without looking; compile with `-std=c++20 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined`; output matches the seven lines.
- [ ] Explain the difference between `f() noexcept` and `noexcept(f())`; state what each does at compile time and runtime.
- [ ] Reproduce Trap 1; explain why the `catch (...)` block does not run and how to handle the error inside the function instead.
- [ ] Reproduce Trap 2; rewrite the wrapper using conditional `noexcept(noexcept(...))` and verify both `noexcept` values with `static_assert`.
- [ ] Reproduce Trap 3; change the move constructor to `noexcept` and show `copies=0 moves=1`; explain `std::move_if_noexcept`.
- [ ] Reproduce Trap 4 and explain why `noexcept(f())` does not evaluate `f` or inspect its body.
- [ ] Reproduce Trap 5; explain why destructors are implicitly `noexcept` and why throwing from a destructor during unwinding terminates.
- [ ] Given three functions (a move constructor, a wrapper around `std::vector::push_back`, and a destructor), decide whether each should be `noexcept(true)`, `noexcept(false)`, or conditional; justify each.
- [ ] Check `std::is_nothrow_move_constructible_v`, `std::is_nothrow_swappable_v`, and `std::is_nothrow_destructible_v` for a small type and fix its declarations so all three are `true`.
- [ ] 10-minute closed-book: write a generic `swap_values(T&, T&)` with conditional `noexcept`, verify it with `static_assert`, and explain what happens if the condition is false.
