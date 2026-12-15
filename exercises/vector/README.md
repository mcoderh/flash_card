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

## Layout

```text
exercises/vector/
├── problems/       # tracked exercise skeletons + work CMakeLists.txt
├── solutions/      # tracked reference solutions
├── work/           # git-ignored personal workspace
│   └── build/      # CMake build tree
├── reset.sh        # wipe work/, copy problems, configure work/build
├── CMakeLists.txt  # reference-solution test project
└── README.md
```

## Start or redo an exercise

```bash
./exercises/vector/reset.sh
```

This removes everything inside `work/` except `.gitignore`, copies `problems/` (including the work `CMakeLists.txt`) into `work/`, and configures:

```text
exercises/vector/work/build
```

Then build and run:

```bash
cmake --build exercises/vector/work/build -j
./exercises/vector/work/build/01_build
```

Run all embedded tests:

```bash
ctest --test-dir exercises/vector/work/build --output-on-failure
```

The tests fail until the corresponding exercise is completed. That is expected.

## Personal answers stay untracked

`work/` is git-ignored. Exercise prompts/tests in `problems/`, the reference solutions in `solutions/`, and the CMake files remain tracked. Your answers will not appear in `git status`.

To disable ASan/UBSan in the work build:

```bash
cmake -S exercises/vector/work -B exercises/vector/work/build \
    -DVECTOR_WORK_SANITIZE=OFF
```

## True/false quiz

`true_false.json` contains **150 true/false questions** covering construction, capacity, access, iterators, modifiers, comparisons, traps, `vector<bool>`, API versions, allocators, exception safety, and implementation limits.

Schema:

```json
{
  "topic": "std::vector",
  "version": 1,
  "questions": [
    {
      "id": 1,
      "question": "…",
      "answer": true,
      "explanation": "…"
    }
  ]
}
```

Validate formatting with:

```bash
python3 -m json.tool exercises/vector/true_false.json > /dev/null
```


## Multiple-choice quiz

`multiple_choice.json` contains **75 multiple-choice questions** covering the same material, including API versions, return types, invalidation, allocators, and exception safety. Fifteen questions have multiple correct answers, and both the question order and option order are shuffled.

Schema:

```json
{
  "topic": "std::vector",
  "version": 2,
  "questions": [
    {
      "id": 1,
      "question": "…",
      "options": ["…", "…", "…", "…"],
      "answers": [0, 2],
      "explanation": "…"
    }
  ]
}
```

`answers` is a non-empty array of zero-based correct option indexes; select one or more. Questions can have a single correct option or multiple correct options.

Generate the interactive page:

```bash
python3 tools/make_multiple_choice_html.py
```

It writes `output/vector-multiple-choice.html`.

## Exercises

| Exercise | Work target | Reference test |
|---|---|---|
| Build fundamentals | `01_build` | `ctest -R 01_build` |
| API drill | `02_api_drill` | `ctest -R 02_api_drill` |
| Bug hunt (8 bugs) | `03_bug_hunt` | `ctest -R 03_bug_hunt` |
| Implementation probe | `04_probe` | `ctest -R 04_probe` |
| Capstone | `05_capstone` | `ctest -R 05_capstone` |

## Reference solutions

`solutions/` contains tracked completed versions. Do not read them until you have attempted the exercise.

To validate the references separately:

```bash
cmake -S exercises/vector -B /tmp/vector-reference-build -DCMAKE_BUILD_TYPE=Debug
cmake --build /tmp/vector-reference-build -j
ctest --test-dir /tmp/vector-reference-build --output-on-failure
```

The root `CMakeLists.txt` also exposes `*_exercise` targets for editing the tracked prompts/tests, but the normal workflow uses `reset.sh` and `work/`.
