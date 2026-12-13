---
axis: B
scenario: type-deduction
syntax: auto
difficulty: intermediate
status: draft
last_reviewed: 2026-12-12
---

# B — `auto` (type deduction)

**Axis B — Diagnose.** The core is reproducing the deduction traps and explaining the fix; the build example exists only to anchor the rules in compilable evidence.

## 1. Define

`auto x = expr;` deduces `x`'s type by the rules for a by-value template parameter, so it drops the expression's reference-ness and top-level `const`/`volatile`; `auto&`, `const auto&`, and `auto&&` add a reference form, while `decltype(auto)` uses `decltype` rules instead of by-value deduction. A braced-init-list used with `=` is the special case that deduces `std::initializer_list<T>` (direct-list-init `auto x{1}` is `int` since C++17).

## 2. Implement

Write a program that:

1. declares `int i = 1`, `const int ci = 42`, and `int& ri = i`;
2. initializes variables with `auto`, `auto&`, `const auto&`, `auto&&`, and both forms of `decltype(auto)` from those expressions;
3. uses `static_assert` with `std::is_same_v` to prove the deduced type of every variable, including the reference and top-level `const` cases;
4. distinguishes top-level from low-level `const` using `const int*` and `int* const`;
5. deduces `std::initializer_list<int>` from `auto one = {1}` and `auto three = {1, 2, 3}`;
6. shows that `auto` on `std::vector<bool>::operator[]` deduces the proxy type, while a `bool` variable receives a real copy;
7. prints the values, list sizes, and the proxy/copy results.

Reference implementation (write your own first):

```bash
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror auto_minimal.cpp -o auto_minimal
./auto_minimal
```

```cpp
// auto_minimal.cpp
#include <initializer_list>
#include <iostream>
#include <type_traits>
#include <vector>

int main() {
    int i = 1;
    const int ci = 42;
    int& ri = i;

    auto a = i;              // int
    auto b = ci;             // int: top-level const dropped
    auto c = ri;             // int: reference dropped
    auto& d = ci;            // const int&
    const auto& e = i;       // const int&
    auto&& f = i;            // int&: forwarding reference
    decltype(auto) g = ci;   // const int: unparenthesized id-expression
    decltype(auto) h = (ci); // const int&: parenthesized expression

    static_assert(std::is_same_v<decltype(a), int>);
    static_assert(std::is_same_v<decltype(b), int>);
    static_assert(std::is_same_v<decltype(c), int>);
    static_assert(std::is_same_v<decltype(d), const int&>);
    static_assert(std::is_same_v<decltype(e), const int&>);
    static_assert(std::is_same_v<decltype(f), int&>);
    static_assert(std::is_same_v<decltype(g), const int>);
    static_assert(std::is_same_v<decltype(h), const int&>);

    const int* pc = &ci;
    auto p = pc;             // const int*: low-level const preserved
    int* const cp = &i;
    auto q = cp;             // int*: top-level const dropped
    static_assert(std::is_same_v<decltype(p), const int*>);
    static_assert(std::is_same_v<decltype(q), int*>);

    auto one = {1};             // std::initializer_list<int>
    auto three = {1, 2, 3};     // std::initializer_list<int>
    static_assert(std::is_same_v<decltype(one), std::initializer_list<int>>);
    static_assert(std::is_same_v<decltype(three), std::initializer_list<int>>);

    std::vector<bool> bits{true, false};
    auto bit = bits[0];         // std::vector<bool>::reference, a proxy
    static_assert(std::is_same_v<decltype(bit), std::vector<bool>::reference>);
    bool real_bit = bits[0];    // real bool copy

    std::cout << a << ' ' << b << ' ' << c << ' ' << d << ' '
              << e << ' ' << f << ' ' << g << ' ' << h << '\n';
    std::cout << "lists: " << one.size() << ' ' << three.size() << '\n';
    std::cout << "bit=" << bit << " real_bit=" << real_bit << '\n';
}
```

Expected output:

```text
1 42 1 42 1 1 42 42
lists: 1 3
bit=1 real_bit=1
```

The important lines are the `static_assert`s: each one is a claim about deduction, checked by the compiler rather than by inspection.

## 3. Recite

### Pick the form by intent

| Intent | Write | Result |
|---|---|---|
| Plain value; copy is fine | `auto` | Drops references and top-level cv-qualifiers |
| Mutate the original | `auto&` | Non-const lvalue reference; rejects rvalues |
| Read without copying | `const auto&` | Binds lvalues and rvalues; no copy |
| Forward / preserve value category | `auto&&` | Lvalue → `T&`, rvalue → `T&&` |
| Preserve exact `decltype` semantics | `decltype(auto)` | May be a reference; lifetime must be proven |
| Value that must stay const | `const auto` | Top-level const kept on the new object |

## 4. Traps

Each snippet is a fragment unless marked complete: wrap it in a function and add the headers it uses (`<cassert>`, `<type_traits>`, `<vector>`, etc.). Do not just read these; compile them and observe.

### Trap 1 — `auto` in a range-for copies

```cpp
std::vector<int> v{1, 2, 3};
for (auto x : v) ++x;          // v stays {1, 2, 3}: x is a copy
for (auto& x : v) ++x;         // v becomes {2, 3, 4}: x refers to the element
```

**Why:** `auto` deduces by value, so the loop variable is a separate object; only `auto&` (or `auto&&`) binds to the element.

### Trap 2 — a braced list deduces `initializer_list`, not a container

```cpp
auto a = {1, 2, 3};      // std::initializer_list<int>
// a.push_back(4);       // error: initializer_list has no push_back
auto b{1};               // int (C++17; before C++17 this was initializer_list<int>)
```

**Why:** `auto` with `=` is the special case where `{...}` deduces `std::initializer_list<T>`; ordinary template deduction does not do this unless the parameter is already `std::initializer_list<T>`. That list is a non-owning view with a fixed size, not a `std::vector`.

### Trap 3 — `vector<bool>` hands back a proxy

```cpp
std::vector<bool> bits{true, false};
auto bit = bits[0];      // std::vector<bool>::reference, not bool
bit = false;             // writes through: bits[0] is now false
bool real = bits[0];     // real bool copy; writing real does not affect bits
assert(bits[0] == false);
real = true;
assert(real == true);
assert(bits[0] == false); // still false
```

**Why:** `auto` preserves class types exactly, and `std::vector<bool>::reference` is a proxy class whose assignment writes back into the packed bit; `bool` forces the conversion to a value.

### Trap 4 — arrays decay under `auto`

```cpp
int arr[3]{};
auto p = arr;            // int* (array-to-pointer decay)
auto& r = arr;           // int(&)[3] (reference to the array)
static_assert(std::is_same_v<decltype(p), int*>);
static_assert(std::is_same_v<decltype(r), int(&)[3]>);
```

**Why:** by-value deduction applies the usual array-to-pointer conversion; `auto&` keeps the array type, which is why `sizeof(r)` is the whole array while `sizeof(p)` is a pointer.

### Trap 5 — `decltype(auto)` can return a dangling reference

Complete file:

```cpp
#include <iostream>
#include <vector>

decltype(auto) bad() {
    std::vector<int> v{1, 2, 3};
    return v[0];          // int& to an element of a destroyed vector
}

int main() {
    std::cout << bad() << '\n';   // use after return
}
```

Compile and observe:

```bash
g++ -std=c++20 -g -fsanitize=address -fno-omit-frame-pointer auto_dangling.cpp -o auto_dangling
ASAN_OPTIONS=detect_stack_use_after_return=1 ./auto_dangling
```

ASan reports a heap-use-after-free.

**Why:** `decltype(v[0])` is `int&`, so `decltype(auto)` preserves the reference; `auto` would have returned a copy and been safe.

### Trap 6 — `auto&` cannot bind a temporary, but `const auto&` and `auto&&` can

```cpp
auto& r1 = std::string("hi");        // error: cannot bind non-const lvalue ref
const auto& r2 = std::string("hi");  // OK: lifetime extended to r2's scope
auto&& r3 = std::string("hi");       // OK: rvalue reference, lifetime extended
```

**Why:** `auto&` is a non-const lvalue reference and cannot bind an rvalue; `const auto&` and `auto&&` can, and binding a temporary to them extends its lifetime to the end of the reference's scope.

### Trap 7 — parentheses change `decltype(auto)`

```cpp
int x = 1;
decltype(auto) a = x;     // int: decltype(x) is the declared type
decltype(auto) b = (x);   // int&: decltype((x)) is an lvalue expression
static_assert(std::is_same_v<decltype(a), int>);
static_assert(std::is_same_v<decltype(b), int&>);
```

**Why:** an unparenthesized id-expression in `decltype` yields the declared type, while a parenthesized one yields a reference for an lvalue; the parentheses are the difference between a copy and a potentially dangling alias.

## 5. Misc

### Use `auto`

- For local implementation details: iterators, lambdas, long template types, and values whose type is obvious from the initializer.
- For lambdas stored locally: `auto f = [](int x) { return x + 1; };` avoids `std::function` type erasure and possible allocation.
- For read-only loops when you want no copies: `for (const auto& item : items)`.
- For structured bindings when you intend a copy: `auto [key, value] = pair;`.

### Do not use `auto`

- In public function signatures, class non-static data members, virtual overrides, or ABI boundaries: the type is part of the contract.
- When numeric width, signedness, or precision matters: `auto n = v.size();` is the container's unsigned `size_type` (usually `std::size_t`), and mixing it with `int` can underflow; `auto x = 0;` is `int`, not a floating-point type.
- When the initializer is a proxy and you need a value: `std::vector<bool>` is the standard example; write `bool` explicitly.
- When preserving a reference would make lifetime hard to prove: prefer a value, or name an owner whose lifetime outlives the reference.
- For function parameters before C++20: `auto` is not a parameter type; C++20 abbreviated templates are a distinct feature and should be constrained with concepts when used.

### Specific cases

- **Range-for:** `auto` copies, `auto&` mutates, `const auto&` reads. For `vector<bool>`, `auto` is still a proxy; `bool` is the value.
- **Structured bindings:** `auto [k, v]` copies the pair or tuple; `auto& [k, v]` aliases it; `const auto&` is read-only.
- **Initializer lists:** `auto x = {…}` is a fixed-size, non-owning `std::initializer_list`; use `std::array` or `std::vector` when you need ownership or mutation. `auto x{1}` is `int` since C++17.
- **Return types:** `auto` returns by value; `decltype(auto)` can return a reference. Never return a reference to a local or a temporary; for public functions, write the return type explicitly.
- **Top-level vs low-level const:** `auto` drops top-level `const` (`const int` → `int`, `int* const` → `int*`) but preserves low-level `const` (`const int*` stays `const int*`). Write `const auto` if the new object must be const.

### Assessment

Review means re-performing these, not re-reading the card.

- [ ] From an empty file, implement the numbered spec in section 2 without looking; before compiling, write down the deduced type of every `auto`/`decltype(auto)` line; compile with `-Wall -Wextra -Wpedantic -Werror`; all `static_assert`s pass and the output matches the expected output.
- [ ] Explain in one sentence why `auto b = ci` loses `const` while `auto& d = ci` keeps it, and why `auto p = pc` keeps `const` when `pc` is `const int*`.
- [ ] Reproduce Trap 1 and show the one-character fix; state whether `const auto&` would also fix it and why.
- [ ] Reproduce Trap 2 and state two operations `std::vector<int>` supports that `std::initializer_list<int>` does not.
- [ ] Reproduce Trap 3 and demonstrate the behavioral difference between `auto bit = bits[0]` and `bool bit = bits[0]`.
- [ ] Reproduce Trap 5 under ASan, explain the fix, and state why plain `auto` does not have the bug.
- [ ] Explain Trap 7 from memory: write both `decltype(auto)` declarations, predict the types, and say when the parenthesized form is desirable.
- [ ] Given a new function body, choose among `auto`, `auto&`, `const auto&`, `auto&&`, and `decltype(auto)` in under 10 seconds and justify the choice with one rule from the table.
- [ ] In a real code review, find one `auto` that hides a copy, a proxy, or a numerical type and propose the explicit alternative.
- [ ] State three situations where `auto` is the wrong choice and give the alternative for each.
