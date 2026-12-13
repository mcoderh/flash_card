# `std::vector` — assessment exercises

These exercises cover the entire `std::vector` Markdown card:

- construction and initialization
- size / capacity / reserve / shrink_to_fit
- access (`[]`, `.at`, `front`, `back`, `data`)
- iterators and range-for
- modifiers (`push_back`, `pop_back`, `resize`, `clear`, `insert`, `emplace`, `erase`, `swap`)
- assignment and `assign`
- comparison and non-member helpers (`std::erase`, `std::erase_if`)
- traps: empty access, `size() - 1`, bounds, copy semantics, invalidation, moved-from state, `vector<bool>`
- implementation observations: growth, contiguity, move, `sizeof`, sanitizer behavior

Each exercise has a `main()` test suite. Compile and run directly:

```bash
g++ -std=c++20 -Wall -Wextra -Wpedantic -Werror \
    exercises/vector/01_build.cpp -o /tmp/ex01
/tmp/ex01
```

For the exercises that intentionally trigger undefined behavior, add sanitizers:

```bash
g++ -std=c++20 -g -fsanitize=address,undefined \
    exercises/vector/03_bug_hunt.cpp -o /tmp/ex03
/tmp/ex03
```

## Exercises

1. **`01_build.cpp`** — fill in the functions; make the embedded tests pass.
2. **`02_api_drill.cpp`** — fill in every API operation; make the drill pass.
3. **`03_bug_hunt.cpp`** — find and fix **8 bugs**; tests must pass under ASan/UBSan.
4. **`04_probe.cpp`** — implement an implementation probe; assert only portable guarantees and print observations.
5. **`05_capstone.cpp`** — small project: implement a vector-based statistics pipeline with tests.

## Reference solutions

`solutions/` contains completed versions. Validate them with:

```bash
./exercises/vector/check_solutions.sh
```

Do not read the solutions until you have attempted the exercise. The tests are the specification; the solutions are only a check.
