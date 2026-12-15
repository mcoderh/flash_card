---
axis: B
scenario: volatile-semantics
syntax: volatile
difficulty: intermediate
status: draft
last_reviewed: 2026-12-15
---

# B — `volatile` (cv qualifier)

**Axis B — Diagnose.** Prerequisite: `B-intermediate-auto-001.md` for cv-qualifier deduction and `B-intermediate-noexcept-001.md` for basic compiler/runtime behavior. Scope: what `volatile` does and does not guarantee, volatile objects and pointers, `const volatile`, volatile member functions, `std::sig_atomic_t` signal flags, and diagnosing thread-synchronization, aliasing, and read-modify-write traps. **Out of scope:** full C++ memory model, acquire/release proofs, lock-free programming, hardware MMIO register maps, and compiler code-generation internals.

## 1. Define

`volatile` is a cv-qualifier that tells the implementation every access to the object is an observable side effect and its value may change by means outside the current evaluation, so volatile loads and stores must actually be performed and cannot be cached or elided; it provides no atomicity, no mutual exclusion, no inter-thread synchronization, and no ordering or visibility guarantees for ordinary shared data.

## 2. Implement

Write a program that:

1. creates a `volatile int flag`, checks `std::is_volatile_v` and `std::remove_volatile_t`, writes it, and reads it back;
2. shows that by-value `auto` drops top-level volatile while `auto&` preserves it;
3. creates `volatile int*` and `const volatile int*`, checks pointer type deductions and adding/discarding volatile conversions;
4. defines a `Register` with `volatile` member functions `read()` and `write(int)` and exercises them through a `volatile Register*`;
5. creates a `volatile std::sig_atomic_t` flag;
6. contrasts `volatile int` with `std::atomic<int>`;
7. prints the observations.

Reference implementation (write your own first):

```bash
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror \
    -fsanitize=address,undefined volatile_probe.cpp -o volatile_probe
./volatile_probe
```

```cpp
// volatile_probe.cpp
#include <atomic>
#include <cassert>
#include <csignal>
#include <iostream>
#include <type_traits>

struct Register {
    int value = 0;
    int read() volatile { return value; }
    void write(int v) volatile { value = v; }
};

int main() {
    volatile int flag = 0;
    static_assert(std::is_volatile_v<decltype(flag)>);
    static_assert(std::is_same_v<std::remove_volatile_t<decltype(flag)>, int>);

    flag = 1;
    const int observed = flag;
    assert(observed == 1);
    std::cout << "is_volatile=yes\n";
    std::cout << "observed=" << observed << '\n';

    auto value = flag;   // by-value auto drops top-level volatile -> int
    static_assert(!std::is_volatile_v<decltype(value)>);
    auto& ref = flag;    // reference deduction preserves volatile
    static_assert(std::is_volatile_v<std::remove_reference_t<decltype(ref)>>);
    std::cout << "auto_drops_volatile=yes\n";

    int plain = 5;
    volatile int* vp = &plain;
    const volatile int* cvp = &plain;
    static_assert(std::is_convertible_v<int*, volatile int*>);
    static_assert(!std::is_convertible_v<volatile int*, int*>);
    static_assert(std::is_same_v<decltype(vp), volatile int*>);
    static_assert(std::is_same_v<decltype(cvp), const volatile int*>);
    assert(*vp == 5 && *cvp == 5);
    std::cout << "pointer_qualification=yes\n";

    Register reg{};
    volatile Register* vreg = &reg;
    vreg->write(7);
    assert(reg.read() == 7);
    std::cout << "volatile_member=yes\n";

    volatile std::sig_atomic_t stop_flag = 0;
    static_assert(std::is_volatile_v<decltype(stop_flag)>);
    std::cout << "sig_atomic_volatile=yes\n";
    std::cout << "volatile_not_atomic="
              << (!std::is_same_v<volatile int, std::atomic<int>> ? "yes" : "no")
              << '\n';
}
```

Expected output:

```text
is_volatile=yes
observed=1
auto_drops_volatile=yes
pointer_qualification=yes
volatile_member=yes
sig_atomic_volatile=yes
volatile_not_atomic=yes
```

`volatile` on `flag` forces the store `flag = 1` and the load `flag` to be separate volatile accesses; `auto value = flag` copies the value into an ordinary `int`, while `auto& ref = flag` keeps a volatile reference to the original object.

## 3. Recite

### Declaration map

| Declaration | Type of the declared name | What is volatile |
|---|---|---|
| `volatile int x;` | `volatile int` | `x` itself; every access to `x` is volatile |
| `int volatile x;` | `volatile int` | Same type; west/east `volatile` are equivalent |
| `volatile int* p;` | pointer to `volatile int` | Pointee access is volatile; `p` can be reassigned |
| `int* volatile p;` | volatile pointer to `int` | Pointer object access is volatile; pointee is ordinary `int` |
| `volatile int* volatile p;` | volatile pointer to volatile `int` | Both pointer and pointee accesses are volatile |
| `const volatile int x;` | const volatile `int` | Read-only volatile object; common for status registers |
| `int f() volatile` | volatile member function | Implicit `this` is `volatile Class*`; callable on volatile objects |
| `int f() const volatile` | const volatile member function | Implicit `this` is `const volatile Class*`; callable on const volatile objects |
| `volatile std::sig_atomic_t flag;` | volatile signal-safe integer | Simple read/write usable in signal handlers |

Read pointer declarations from right to left: `volatile int* p` means “`p` is a pointer to a `volatile int`”; `int* volatile p` means “`p` is a volatile pointer to `int`.”

### `volatile`, `const`, and `std::atomic`

| Property | `const` | `volatile` | `std::atomic<T>` |
|---|---|---|---|
| Main purpose | Non-modifiable access path | Observable access for externally changed objects | Atomic and thread-safe shared data |
| Prevents compiler eliding access | Not its purpose | Yes — volatile loads/stores are observable side effects | Yes for atomic operations |
| Guarantees atomic read-modify-write | No | No | Yes for atomic operations |
| Provides inter-thread synchronization | No | No | Yes, according to `std::memory_order` |
| Establishes happens-before | No | No | Yes with acquire/release or stronger orders |
| Prevents data races between threads | No | No; non-atomic conflicting accesses are still UB | Yes for atomic objects properly accessed |
| Can combine with the other qualifier | `const volatile` is allowed | `const volatile` is allowed | Keep `std::atomic` itself non-volatile; use atomic ops |
| Typical use | API read-only contract, const objects | Memory-mapped I/O registers, signal flags, `setjmp`/`longjmp` locals | Shared counters, flags, handoff between threads |

### Pointer and conversion rules

| Conversion | Allowed? | Note |
|---|---|---|
| `int*` → `volatile int*` | Implicit | Adding volatile is always allowed |
| `volatile int*` → `int*` | Not implicit | Requires explicit cast, which discards volatile and is usually wrong |
| `int*` → `const volatile int*` | Implicit | Adding const and volatile is allowed |
| `const volatile int*` → `volatile int*` | Not implicit | Discards const |
| `volatile int` → `int` copy | Allowed | Reading a volatile object produces a value; top-level volatile is dropped in the copy |
| `auto x = volatile_obj;` | Deduces non-volatile `T` | By-value deduction drops top-level cv-qualifiers |
| `auto& r = volatile_obj;` | Deduces `volatile T&` | Reference deduction preserves cv-qualification |
| Accessing volatile object through non-volatile glvalue | Undefined behavior | Do not `const_cast`/`reinterpret_cast` volatile away |

### When `volatile` is appropriate

- Memory-mapped hardware registers whose values can change asynchronously between accesses; each required hardware read or write must be a distinct volatile access.
- Objects modified by an asynchronous signal handler: a `volatile std::sig_atomic_t` flag is the classic single-byte/signal-safe communication mechanism; operations in the handler must still be async-signal-safe.
- Local automatic variables modified between `setjmp` and `longjmp`: the standard makes non-volatile modified locals indeterminate after `longjmp`; volatile preserves the value.
- Not for thread synchronization, thread-safe counters, or publishing data between threads: use `std::atomic<T>`, `std::atomic_ref<T>` (C++20), mutexes, or condition variables.
- Not as a general optimization barrier or substitute for `std::atomic`: it does not prevent CPU reordering or provide memory fences between threads.
- Avoid read-modify-write operations (`++`, `--`, compound assignment) on volatile scalars: they are still non-atomic, and C++20 deprecates increment/decrement on volatile-qualified arithmetic types (GCC warns with `-Wvolatile`). Write explicit separated load/store if MMIO requires it, or use atomics for shared data.

## 4. Traps

Each snippet is a fragment unless marked complete: wrap it in a function and add the headers it uses. Do not just read these; compile them and observe.

### Trap 1 — `volatile` is not atomic and is not safe for shared counters

Complete file:

```cpp
#include <iostream>
#include <thread>
#include <vector>

volatile int counter = 0;

int main() {
    std::vector<std::thread> threads;
    for (int t = 0; t < 4; ++t) {
        threads.emplace_back([] {
            for (int i = 0; i < 100000; ++i) {
                ++counter;   // data race: load, add, store is not atomic
            }
        });
    }
    for (auto& t : threads) t.join();
    std::cout << "counter=" << counter << '\n';
}
```

Compile with threads and run:

```bash
g++ -std=c++20 -O2 -pthread volatile_counter.cpp -o volatile_counter
./volatile_counter
```

The output is typically less than `400000` (for example `counter=217843`), but it is unspecified and the program has undefined behavior from the data race. Even a run that happens to print `400000` is still UB.

**Why:** `++counter` expands to a volatile load, an addition, and a volatile store; another thread can interleave between them, losing updates. Volatile does not make the read-modify-write atomic and does not prevent race conditions. For shared data use `std::atomic<int> counter{0}; ++counter;`; `++` on an atomic is an atomic fetch-add. C++20 also deprecates `++`/`--` on volatile arithmetic types, and GCC warns under `-Wvolatile`.

### Trap 2 — `volatile` is not a memory fence or release/acquire synchronization

```cpp
int payload = 0;
volatile bool ready = false;

// Thread 1:
payload = 42;
ready = true;              // volatile store, but not a release operation

// Thread 2:
while (!ready) { }         // volatile load, but not an acquire operation
std::cout << payload;      // data race on non-atomic payload; may see 0 or UB
```

**Why:** volatile forces the `ready` load/store to occur, but it does not order non-volatile `payload` accesses with respect to other threads, does not synchronize-with anything, and does not make `payload` safe to read concurrently. Use an atomic flag with release/acquire ordering:

```cpp
int payload = 0;
std::atomic<bool> ready{false};

// Thread 1:
payload = 42;
ready.store(true, std::memory_order_release);

// Thread 2:
while (!ready.load(std::memory_order_acquire)) { }
std::cout << payload;      // safe after acquire observes the release store
```

The release store publishes the payload write; the acquire load that reads `true` synchronizes with it.

### Trap 3 — casting away `volatile` and using a non-volatile glvalue is undefined behavior

```cpp
volatile int reg = 0;
int* p = const_cast<int*>(&reg);   // discards volatile
*p = 1;                            // UB: volatile object accessed through non-volatile glvalue
// Compiler may optimize away or merge accesses to *p because it no longer knows it is volatile.
```

**Why:** removing volatile from the type tells the compiler the object is ordinary memory, so it may cache, combine, or eliminate accesses that must remain observable. The standard treats accessing an object defined volatile through a non-volatile glvalue as undefined behavior. Keep the type `volatile int*` and perform each required access through it; never use `const_cast` to discard volatile in order to silence a compiler error.

### Trap 4 — `volatile int*` and `int* volatile` are different types

```cpp
int a = 1;
int b = 2;

volatile int* p = &a;        // pointer to volatile int; p itself is reassignable
int* volatile q = &a;        // volatile pointer to int; *q is ordinary int

static_assert(std::is_same_v<decltype(p), volatile int*>);
static_assert(std::is_same_v<decltype(q), int* volatile>);

p = &b;                      // OK: changes the pointer object p (non-volatile)
*q = 3;                      // OK: modifies ordinary int through q
// int& r = *p;              // error: discards volatile from *p

volatile int* const cp = &a; // const pointer to volatile int
// cp = &b;                  // error: cp is const
```

**Why:** cv-qualifiers before `*` qualify the pointee; cv-qualifiers after `*` qualify the pointer object itself. Mixing them up either forces every pointer load/store to be volatile (when you meant the register) or leaves the target accesses non-volatile (when you meant to touch a hardware register). Adding volatile to a pointee is implicit; dropping it is not, and should be done only if the object was never actually volatile.

### Trap 5 — top-level volatile is dropped by value copies and by-value `auto`

```cpp
#include <type_traits>

volatile int hardware_flag = 1;
auto value = hardware_flag;        // int: top-level volatile dropped
static_assert(!std::is_volatile_v<decltype(value)>);

auto& ref = hardware_flag;         // volatile int&: preserves volatile
static_assert(std::is_volatile_v<std::remove_reference_t<decltype(ref)>>);
```

**Why:** copying a volatile object reads it once and stores the result in an ordinary object; the copy is not volatile and the compiler may reuse it freely. By-value deduction drops top-level cv-qualifiers just like `const`; use `volatile int*` or `volatile int&` (or keep the volatile object itself) if every access must remain volatile. Volatile-qualified function parameters and return types are also deprecated in C++20 (`-Wvolatile`); pass a `volatile` pointer/reference instead of relying on by-value `volatile` parameters.

## 5. Misc

### Compiler and language rules

- Every lvalue-to-rvalue conversion on a volatile object is a side effect the implementation must perform; writes through a volatile glvalue are also observable side effects.
- The compiler may not assume a volatile object's value stays constant between two reads, so it reloads on each volatile read; it may still reorder unrelated non-volatile computations in ways that are not observable in the abstract machine.
- `volatile` is not a memory fence, does not imply `std::memory_order`, and does not prevent CPU or compiler reordering of non-volatile accesses around it; use atomics with explicit orders for inter-thread ordering.
- Top-level cv-qualifiers are dropped in by-value copies and parameter adjustments, as with `const`; pointers/references preserve volatile qualification of the access path.
- `std::is_volatile_v<T>`, `std::remove_volatile_t<T>`, `std::add_volatile_t<T>`, and `std::is_volatile_v` in type traits inspect or modify the qualifier.
- `const volatile` objects are both non-modifiable through the glvalue and accessed volatilely; useful for read-only hardware status registers.
- `volatile` member functions are declared like `const` member functions and make `this` a `volatile Class*`; a function must be `volatile` (or `const volatile`) to be called on a volatile object.
- C++20 deprecates increment/decrement on volatile-qualified arithmetic types and volatile-qualified function parameters/return types; GCC reports `-Wvolatile`. Prefer explicit volatile loads/stores for MMIO or atomics for concurrency.

### Practical guidance

- Ordinary application variables should be `const` or mutable as appropriate, not `volatile`; adding `volatile` to local loop counters or shared data usually signals a misconception and can slow code down.
- For threads, use `std::atomic<T>` or `std::atomic_ref<T>` (C++20) with the correct memory order; for mutual exclusion use `std::mutex`/`std::condition_variable`.
- For signal handlers, use `volatile std::sig_atomic_t` for simple flags and keep handler code async-signal-safe.
- For memory-mapped I/O, isolate volatile pointer access in a small hardware-register layer; use explicit load/store and avoid compound operations unless hardware semantics are documented.
- For `setjmp`/`longjmp`, make locals modified after `setjmp` volatile if their values must survive the `longjmp`; prefer C++ exceptions/RAII over `setjmp` in modern code.
- Do not cast away `volatile` to call a non-volatile API on a real volatile object; fix the API or copy the value through an explicit volatile read into a temporary ordinary value.

### Assessment

Review means re-performing these, not re-reading the card.

- [ ] From an empty file, implement the numbered spec in section 2 without looking; compile with `-std=c++20 -Wall -Wextra -Wpedantic -Werror -fsanitize=address,undefined`; output matches the seven lines.
- [ ] Explain what `volatile` guarantees about loads/stores and what it does not guarantee about atomicity, ordering, and synchronization.
- [ ] Reproduce Trap 1 with multiple threads; fix it with `std::atomic<int>` and explain why the original has undefined behavior even if a run prints `400000`.
- [ ] Reproduce Trap 2 conceptually; rewrite the handoff with `std::atomic<bool>` release/acquire and explain how synchronizes-with makes the payload read safe.
- [ ] Reproduce Trap 3; explain why accessing a volatile object through a non-volatile glvalue is UB and fix the code by preserving `volatile int*`.
- [ ] Reproduce Trap 4; write the types of `volatile int*`, `int* volatile`, and `volatile int* volatile`, and explain allowed/implicit conversions.
- [ ] Reproduce Trap 5; show where top-level volatile is dropped and how to keep volatile access through a pointer or reference.
- [ ] Given three scenarios (MMIO register, signal flag, shared thread counter), choose `volatile`, `volatile std::sig_atomic_t`, or `std::atomic<T>` and justify each.
- [ ] Explain why `volatile int counter; ++counter;` is not thread-safe and why GCC warns with `-Wvolatile` in C++20.
- [ ] 10-minute closed-book: write a minimal `volatile` register-read/write wrapper and an atomic release/acquire flag handoff, and list the guarantees each one provides.
