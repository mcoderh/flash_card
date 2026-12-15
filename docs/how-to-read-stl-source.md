# How to Read STL Source Code

A practical guide to reading the implementation of a standard-library component — container, iterator, algorithm, allocator, smart pointer, or string — without getting lost in macros and portability branches.

The goal is not to read the whole library. The goal is to build a correct mental model of **one component** in **one implementation** under **one standard**, then trace the code paths that matter.

## 1. Choose one target

Do not start with “the STL.” Pick one component:

```text
std::vector
std::array
std::deque
std::list
std::map
std::unordered_map
std::string
std::shared_ptr
std::sort
```

Then choose:

- **One implementation:** libstdc++ (GCC), libc++ (Clang), or MSVC STL.
- **One standard mode:** preferably C++20 or later.
- **One instantiation:** e.g. `std::vector<int>`, `std::map<int, std::string>`, not a fully generic type.

Read the standard interface first, then one concrete implementation.

## 2. Build the mental model before reading

Write a small toy implementation of the core idea. It does not need to be production quality.

Examples:

- `vector`: a `T* begin`, `T* end`, `T* end_cap`; implement `push_back`, `reserve`, destructor, copy, move.
- `list`: nodes with `prev`/`next`, a sentinel node, `insert`, `erase`.
- `map`: a balanced binary search tree and one insertion path.
- `shared_ptr`: a control block with a strong count and weak count.
- `sort`: a simplified quicksort or introsort.

The toy teaches the invariants. The real source then becomes “the same idea, plus allocators, ABI, assertions, and standards branches.”

Common invariants:

```text
begin <= end <= end_cap
size = end - begin
capacity = end_cap - begin
```

or, for a tree:

```text
left subtree < node < right subtree
```

## 3. Find the implementation files

### libstdc++ (GCC)

Entry headers:

```text
/usr/include/c++/<version>/vector
/usr/include/c++/<version>/map
/usr/include/c++/<version>/algorithm
/usr/include/c++/<version>/memory
```

Implementation headers:

```text
/usr/include/c++/<version>/bits/
```

Useful starting points:

| Component | Implementation files |
|---|---|
| `vector` | `bits/stl_vector.h`, `bits/vector.tcc`, `bits/stl_bvector.h` |
| `array` | `bits/stl_array.h` |
| `deque` | `bits/stl_deque.h`, `bits/deque.tcc` |
| `list` | `bits/stl_list.h`, `bits/list.tcc` |
| `map` / `set` | `bits/stl_map.h`, `bits/stl_set.h`, `bits/stl_tree.h` |
| `unordered_map` | `bits/unordered_map.h`, `bits/hashtable.h` |
| `string` | `bits/basic_string.h`, `bits/basic_string.tcc`, `bits/cow_string.h` |
| Algorithms | `bits/stl_algo.h`, `bits/stl_algobase.h`, `bits/ranges_algo.h` |
| Iterators | `bits/stl_iterator.h`, `bits/stl_iterator_base_types.h` |
| Allocators | `bits/allocator.h`, `bits/alloc_traits.h`, `bits/new_allocator.h` |
| Smart pointers | `bits/shared_ptr.h`, `bits/shared_ptr_base.h`, `bits/unique_ptr.h` |

Find the version:

```bash
g++ -dumpfullversion
find /usr/include/c++ -name 'stl_vector.h'
```

Entry headers usually include the `bits/` implementation files.

### libc++ (Clang/LLVM)

```text
libcxx/include/vector
libcxx/include/__vector/
libcxx/include/map
libcxx/include/__tree/
libcxx/include/__hash_table/
libcxx/include/algorithm
```

### MSVC STL

```text
stl/inc/vector
stl/inc/xmemory
stl/inc/map
stl/inc/unordered_map
stl/inc/algorithm
```

### Online source

- GCC/libstdc++: <https://github.com/gcc-mirror/gcc/tree/master/libstdc++-v3/include/bits>
- libc++: <https://github.com/llvm/llvm-project/tree/main/libcxx/include>
- MSVC STL: <https://github.com/microsoft/STL/tree/main/stl/inc>

## 4. Read in layers

Do not read a header top-to-bottom. Read the layers in this order.

### Layer 1 — public interface

Open the entry header and identify the public surface:

- member types
- constructors and destructor
- assignment
- element access
- iterators
- capacity
- modifiers
- non-member helpers

For a container, this tells you what the implementation must provide.

### Layer 2 — representation

Find the private data members or the base class that stores them.

Examples:

- `vector`: `_Vector_impl_data` with `_M_start`, `_M_finish`, `_M_end_of_storage`.
- `list`: node pointers and the sentinel.
- `map`: the tree header and node links.
- `shared_ptr`: pointer plus control-block pointer.

Write the layout down. Most operations are pointer bookkeeping over this layout.

### Layer 3 — constructors, destructor, assignment

Read how the representation is initialized, copied, moved, and destroyed.

Pay attention to:

- allocation
- exception safety
- moved-from state
- allocator propagation
- self-assignment

### Layer 4 — core operations

Pick the two or three operations that define the component:

| Component | Read first |
|---|---|
| `vector` | `push_back`, `reserve`, `resize`, `clear` |
| `list` | `insert`, `erase`, `splice` |
| `map` | `insert`, `erase`, `find`, rebalancing |
| `unordered_map` | hash, bucket lookup, rehash |
| `shared_ptr` | constructor, destructor, `use_count`, control block |
| `sort` | partitioning, recursion, insertion-sort cutoff |

Trace one concrete instantiation. For example, follow `std::vector<int>` through `_M_realloc_insert`:

1. compute the new length
2. allocate new storage
3. move/copy existing elements
4. construct the new element
5. destroy old elements
6. deallocate old storage
7. update the three pointers

That sequence is the component.

### Layer 5 — iterators, allocators, and traits

Only after the core behavior is clear:

- iterator categories and iterator types
- `allocator_traits`
- `pointer_traits`
- `iterator_traits`
- `std::move_if_noexcept`
- SFINAE / concepts / requires clauses

### Layer 6 — specializations and edge cases

Read these last:

- `vector<bool>`
- `basic_string` small-string optimization
- `map`/`set` tree sentinels
- `unordered_*` rehash policy
- debug-mode wrappers
- C++23/26 additions

## 5. Survive the macros

Macros usually belong to one of these groups:

| Macro family | Purpose |
|---|---|
| `_GLIBCXX20_CONSTEXPR` | `constexpr` in C++20, empty earlier |
| `_GLIBCXX_NOEXCEPT` | `noexcept` under a standard mode |
| `_GLIBCXX_NODISCARD` | `[[nodiscard]]` |
| `__glibcxx_assert` | debug assertion or no-op |
| `_GLIBCXX_DEBUG` | debug wrapper with checked iterators |
| `_GLIBCXX_USE_CXX11_ABI` | ABI switches, especially for `string` |
| `__cpp_lib_*` | feature-test guards |
| `_Require` / `enable_if` | overload participation |
| `_Alloc_traits` | allocator normalization |
| `_GLIBCXX_BEGIN_NAMESPACE_CONTAINER` | inline ABI namespace |

Strategies:

1. **Read one branch.** Pretend `__cplusplus >= 202002L`, default allocator, no `_GLIBCXX_DEBUG`.
2. **Ignore ABI and portability switches** until the core algorithm is clear.
3. **Expand only when confused.** Preprocess a tiny file and search for one function.
4. **Use clangd/IntelliSense** with the right `-std` and include paths so inactive branches are greyed out.
5. **Do not define `_GLIBCXX_DEBUG`** while learning the normal implementation; it changes the types you are reading.

Useful commands:

```bash
# Include chain
echo '#include <vector>' | g++ -std=c++20 -H -x c++ -fsyntax-only -

# Preprocessed output, then search for one function
g++ -std=c++20 -E -P probe.cpp > probe.ii
grep -n "_M_realloc_insert" probe.ii

# Macro definitions
g++ -std=c++20 -dM -E -x c++ /dev/null | grep _GLIBCXX
```

A `compile_flags.txt` helps clangd:

```text
-std=c++20
-I/usr/include/c++/15
-I/usr/include/x86_64-linux-gnu/c++/15
```

## 6. Connect source to behavior with a debugger

Write a tiny program that exercises one path:

```cpp
#include <vector>

int main() {
    std::vector<int> v;
    for (int i = 0; i < 20; ++i) v.push_back(i);
}
```

Compile without optimization:

```bash
g++ -std=c++20 -O0 -g probe.cpp -o probe
```

In `gdb`:

```gdb
break std::vector<int, std::allocator<int> >::_M_realloc_insert
run
p this->_M_impl._M_start
p this->_M_impl._M_finish
p this->_M_impl._M_end_of_storage
p this->size()
p this->capacity()
```

Step through and watch the three pointers. This is often faster than reading hundreds of template lines.

Other useful tools:

```bash
# Inspect class layout
g++ -std=c++20 -fdump-lang-class -c probe.cpp

# Catch memory misuse while experimenting
g++ -std=c++20 -g -fsanitize=address,undefined probe.cpp -o probe
```

## 7. Separate guarantees from implementation choices

The source shows one implementation’s choices:

- growth factor
- exact capacity
- node layout
- hash policy
- small-string buffer size
- debug instrumentation

The standard shows what every implementation must guarantee:

- complexity
- iterator invalidation
- exception guarantees
- value semantics
- ordering requirements

Read the standard clause or cppreference alongside the source. Never infer a portable rule from a single implementation.

## 8. Compare implementations only later

After one implementation makes sense, compare:

- libstdc++ vs libc++ vs MSVC STL
- normal vs debug mode
- C++17 vs C++20 vs C++23 branches

Differences reveal which parts are standard requirements and which are implementation choices.

## 9. Suggested reading orders

### Sequence containers

1. `array` — simplest fixed-size layout
2. `vector` — contiguous dynamic array
3. `deque` — segmented storage
4. `list` / `forward_list` — node-based storage

### Ordered containers

1. `set` / `map`
2. the shared tree implementation
3. insertion and rebalancing
4. iterator and node handles

### Unordered containers

1. `unordered_set` / `unordered_map`
2. hash and bucket lookup
3. rehash policy
4. node allocation

### Algorithms

1. `find`, `copy`, `fill`
2. `sort` / `stable_sort`
3. `lower_bound` / `upper_bound`
4. ranges versions after the classic algorithms

### Smart pointers

1. `unique_ptr`
2. `shared_ptr` control block
3. `weak_ptr`
4. `make_shared` / `allocate_shared`

## 10. What to avoid

- Do not read the entire `bits/` directory.
- Do not start with the most macro-heavy code.
- Do not read `_GLIBCXX_DEBUG` wrappers before the normal implementation.
- Do not read all allocator branches on the first pass.
- Do not assume one implementation’s growth factor is a standard rule.
- Do not read three implementations simultaneously.
- Do not skip the public interface and jump into helper functions.

## 11. A practical first session

1. Pick one component and one instantiation.
2. Write the toy model.
3. Read the representation.
4. Read constructors/destructor.
5. Read two core operations.
6. Set a debugger breakpoint on one of them.
7. Write down the invariants.
8. Read the standard wording for those operations.
9. Only then read the iterator/allocator helpers.

The test of understanding is not “I read the file.” It is:

> Given a small program, I can predict which helper the implementation will call, what the three pointers or node links will become, and what the standard guarantees.
