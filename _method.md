# C++ Flash Card — Method Summary

## What it is
A C++ flash card is a **minimal, self-contained, verifiable modern C++ skill unit**. Its purpose is not to record knowledge, but to force one complete "read thick → read thin" cycle (Hua Luogeng's method) and leave checkable evidence behind. Unlike Anki cards, which test recall, a C++ flash card tests whether you can **produce from scratch, explain, and judge when not to use** a feature.

## Card structure

### Axis A layout (required for Axis A physical cards)

These five prompt-section names are shared by an Axis A Markdown card and its physical card, so the prompt mapping is one-to-one. An optional **Terminologies** reference section may follow **Traps** and precede **Misc**; it is Markdown reference material and has no physical-card counterpart.

1. **Define** — the one-sentence definition in your own words, not the book's. If you can't write it, you haven't read it thin yet.
2. **Implement** — first a short human-language spec: “Write a program that:” followed by numbered steps and expected observations; then a reference implementation. It must compile and run with expected output and include **type/behavior verification** (`static_assert`, `std::is_same_v`, `typeid`, or behavioral assertion), not just "looks right."
3. **Recite** — the compact API map or decision map you must be able to reproduce from memory: names, rules, and version markers.
4. **Traps** — deliberately broken code, observe how it breaks. Prefer running under ASan/TSan and capturing the report. Each trap gets one sentence on *why*.
5. **Misc** — the thin judgment output: when to use, when not to use, alternatives, access/capacity rules, and implementation caveats, followed by an `### Assessment` checklist. Each assessment item is an action you can perform independently, without references; all boxes checked = card passed.

### Other axes

Axis B and C may use a different section structure suited to their capability. The Markdown card remains the source of truth, and every prompt/keyword on a physical card must still have an explanation in the Markdown card.

## Card lifecycle

- **Create**: one card per half-day "thick → thin" cycle. Thick phase: consult references, write variants, compile and observe. Thin phase: close all references, write the card sections from scratch.
- **Review**: do not re-read the card. **Re-perform the assessment checklist.** E.g. for `std::vector`: rewrite the minimal program from an empty file, reproduce the empty-access or copy trap, and recite the API map plus the size/capacity rules. Failure = card not yet passed; go back to the Markdown file.
- **Retire**: when you use the feature correctly in real code without thinking, and can spot misuse in code review at a glance. Retire = move from "practice" to "internalized," not delete.
- **Revise**: every time real-world experience conflicts with a judgment rule, update the card. Cards get more precise with practice.

## Axes (capability tags)

Each card belongs to exactly one axis. If a card seems to fit two, split it into two cards.

The initial set is **A, B, C**. The set is open: add an axis when a capability is distinct enough to track separately, not merely a new topic. A new axis should have:
- assessment checklist items that differ in kind from the existing axes;
- its own examples and failure modes;
- a clear answer to "what does weak in this axis look like?"

Use the next unused letter (D, E, ...), add it below with the same format, and keep existing letters stable once cards use them.

- **Axis A — Build**: the assessment centers on "write a working thing from scratch, no references." Trains production ability. Examples: `std::vector` build, `unique_ptr`, RAII wrapper, Rule-of-Five class, concept-constrained template, simple coroutine generator.
- **Axis B — Diagnose**: counterexamples are the core; the assessment centers on "reproduce the trap, explain why, give the fix." Trains debugging ability. Examples: `std::vector` trap set, `auto` deduction traps, dangling references, `vector<bool>` proxy, iterator invalidation, data races.
- **Axis C — Judge**: judgment rules are the core; the assessment centers on "given a design choice, say which to use, why, and what the alternative is." Trains decision-making. Examples: choosing `vector` vs `array`/`deque`/`list`/`span`, `variant` vs inheritance, `expected` vs exceptions, when a template is over-engineering, `string_view` vs `string` return.

### Why axes
Without axes, cards become a flat list of syntax points with no structure and no way to see which capability is weak. With axes, you can always answer: *Which capability am I training now? Which is weakest?* Axis progress ratios guide which axis new cards should target.

## Storage and format

- **Markdown file per card** (the "thick" layer, full card sections). Filename: `axis-difficulty-topic-NNN.md`, e.g. `A-starter-vector-001.md`, `B-intermediate-auto-001.md`, `D-advanced-coroutine-001.md`. `difficulty` is `starter`/`intermediate`/`advanced`, `topic` is one lowercase word, and `NNN` is a topic-local sequence: the next free number for that topic, independent of axis and difficulty (so `vector` owns `001`, `002`, …).
- **`index.yaml` is the catalog**: it maps each topic-local ID (`topic-NNN`, e.g. `vector-001`) to its current `file` and full `topic`, plus optional physical-card paths. Keep it in sync when a card's axis, difficulty, topic, or physical paths change; use the next free `NNN` for that topic.
- Optional YAML front matter: `axis`, `scenario`, `syntax`, `difficulty: starter/intermediate/advanced`, `status: draft/passed/retired`, `last_reviewed`. `difficulty` measures prerequisite depth, not axis: `starter` = first contact with the feature; `intermediate` = combines core mechanics; `advanced` = multiple prerequisites or systems-level edge cases. Enables filtering "not yet passed" and "due for review."
- **Printable HTML**: `output/` is the combined preview/print folder: `python3 tools/md_to_print_html.py` regenerates the A4 card HTML and `output/index.html`, and the 90×54 mm physical-card files live there too. `./tools/preview.sh` regenerates and serves the whole folder locally. The Markdown remains the source of truth; the HTML is for reading and printing.
- **Reading STL source**: see `docs/how-to-read-stl-source.md` for a layered approach to implementation headers, macros, debugger tracing, and standard-vs-implementation guarantees.
- **Exercises**: `exercises/<topic>/` holds graded practice (build drills, API drills, bug hunts, probes, capstones, and true/false quizzes). `problems/` holds tracked prompts/tests; `reset.sh` wipes `work/`, copies the problems and CMake files, and configures `work/build`; `solutions/` holds tracked reference versions. Personal answers in `work/` are git-ignored. CMake/CTest validates the references.
- **Quiz HTML**: `tools/make_true_false_html.py` and `tools/make_multiple_choice_html.py` generate the interactive quiz pages from their JSON files; the print index links to both.
- Keep in a Git repo — commit history is evidence of the learning trajectory.
- **Physical flash cards** (the "thin" layer, daily review surface): 9×5.4 cm preferred over 4×7 cm. Axis A physical cards carry five sections: **Define** (questions/keywords), **Implement** (production prompt), **Recite** (keyword map), **Traps** (trap keywords), **Misc** (other keywords). Other axes may use a different structure. No answers or hints; mark APIs introduced after C++98 with a superscript version. Write the global physical-card index and last-modified date in the corner; color/mark the corner by axis.
  - **Rule**: no physical card is made until the corresponding Markdown card's assessment checklist is complete. The physical card can only contain things you've already proven you can do; its only job is to keep them fresh. Every prompt or keyword on the physical card must have an explanation in the Markdown card; the physical card is never the only source.
  - Physical cards are for **active recall**, not re-reading. Front up → produce the answer → flip. Fail → back to the Markdown file.

## Anti-patterns to avoid

- Card-making as the activity. The Markdown card is the real work; the physical card is just the daily-review surface.
- Re-reading cards instead of re-performing the assessment checklist.
- Reading thick without ever reading thin (the past failure mode: lots of input, no compressed judgment rules).
- Treating a book as a thing to finish rather than a tool to use. Books are one input among many, alongside compiler errors, real codebases, production incidents, code review, and your own broken programs.
- Keeping books/cards pristine. Physical traces (annotations, folded corners, marked-up pages) are evidence of use, not damage.

## Goal this system serves

The standard is not "I know the language." It is: **given an unfamiliar problem, produce a working, correct, reasonably efficient C++ solution without a tutorial, and explain why it is correct.** Concretely:
1. Design a type from scratch without copying a pattern.
2. Read a compiler error and know what to change.
3. Predict how a piece of code behaves under pressure (allocation failure, concurrency, moved-from use, optimizer effects).
4. Navigate an unfamiliar codebase and make a targeted change.

Confidence comes from **accumulated evidence that you can close the loop yourself**, not from syllabus coverage.

## First-level checklist (target: syntax fluency)

Aim to do all of these **from memory, in a real program, without references**:
- [ ] Rule-of-Five class with correct copy/move/destructor semantics; know when you need none of them
- [ ] Concept-constrained function template; read the error when a type doesn't satisfy it
- [ ] `std::ranges` pipeline that filters, transforms, takes first N
- [ ] `constexpr` function used in a `static_assert`
- [ ] Lambda with capture; know when `std::function` vs template parameter
- [ ] `std::variant` + `std::visit` dispatcher
- [ ] `std::optional`-returning function, empty case handled idiomatically
- [ ] Simple coroutine generator (`co_yield`) consumed with range-for
- [ ] RAII wrapper around a C API (e.g. `FILE*`) with correct move semantics
- [ ] `std::span`-based function working on both `std::vector` and a C array

## Reference card — `std::vector`
`A-starter-vector-001.md` is the worked example: one-sentence definition, from-scratch vector program, empty-access/copy traps, API map plus size/capacity/access rules, and the assessment checklist. Use it as the template for new cards.

## Cards written
- `A-starter-vector-001.md` — `std::vector` build + API map
- `A-starter-array-001.md` — `std::array` build + API map
- `B-intermediate-auto-001.md` — `auto` deduction
- `B-advanced-vector-002.md` — `std::vector` internals
- `C-intermediate-container-001.md` — choosing a sequence container