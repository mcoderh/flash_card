# C++ Flash Card — Method Summary

## What it is
A C++ flash card is a **minimal, self-contained, verifiable modern C++ skill unit**. Its purpose is not to record knowledge, but to force one complete "read thick → read thin" cycle (Hua Luogeng's method) and leave checkable evidence behind. Unlike Anki cards, which test recall, a C++ flash card tests whether you can **produce from scratch, explain, and judge when not to use** a feature.

## Card structure — five sections

1. **One-sentence definition** — in your own words, not the book's. If you can't write it, you haven't read it thin yet.
2. **Minimal runnable example** — written from an empty file, no references, compiles and runs with expected output. Must include **type/behavior verification** (`static_assert`, `std::is_same_v`, `typeid`, or behavioral assertion), not just "looks right."
3. **Counterexamples / common traps** — deliberately broken code, observe how it breaks. Prefer running under ASan/TSan and capturing the report. Each trap gets one sentence on *why*.
4. **Judgment rules** — when to use, when not to use, what the alternative is. This is the output of "reading thin" and must directly guide the next real coding decision.
5. **Acceptance criteria** — a checklist where each item is an action you can perform independently, without references. All boxes checked = card passed.

## Card lifecycle

- **Create**: one card per half-day "thick → thin" cycle. Thick phase: consult references, write variants, compile and observe. Thin phase: close all references, write the five sections from scratch.
- **Review**: do not re-read the card. **Re-perform the acceptance criteria.** E.g. for `shared_ptr`: rewrite the minimal example from an empty file, rewrite the cyclic-reference counterexample, state the three judgment rules aloud. Failure = card not yet passed; go back to the Markdown file.
- **Retire**: when you use the feature correctly in real code without thinking, and can spot misuse in code review at a glance. Retire = move from "practice" to "internalized," not delete.
- **Revise**: every time real-world experience conflicts with a judgment rule, update the card. Cards get more precise with practice.

## Axes (capability tags)

Each card belongs to exactly one axis. If a card seems to fit two, split it into two cards.

The initial set is **A, B, C**. The set is open: add an axis when a capability is distinct enough to track separately, not merely a new topic. A new axis should have:
- acceptance criteria that differ in kind from the existing axes;
- its own examples and failure modes;
- a clear answer to "what does weak in this axis look like?"

Use the next unused letter (D, E, ...), add it below with the same format, and keep existing letters stable once cards use them.

- **Axis A — Build**: acceptance criteria center on "write a working thing from scratch, no references." Trains production ability. Examples: `shared_ptr`, `unique_ptr`, RAII wrapper, Rule-of-Five class, concept-constrained template, simple coroutine generator.
- **Axis B — Diagnose**: counterexamples are the core; acceptance criteria center on "reproduce the trap, explain why, give the fix." Trains debugging ability. Examples: `auto` deduction traps, dangling references, `vector<bool>` proxy, iterator invalidation, data races, `shared_ptr` cycles.
- **Axis C — Judge**: judgment rules are the core; acceptance criteria center on "given a design choice, say which to use, why, and what the alternative is." Trains decision-making. Examples: `variant` vs inheritance, `expected` vs exceptions, when `shared_ptr` is wrong, when a template is over-engineering, `string_view` vs `string` return.

### Why axes
Without axes, cards become a flat list of syntax points with no structure and no way to see which capability is weak. With axes, you can always answer: *Which capability am I training now? Which is weakest?* Axis progress ratios guide which axis new cards should target.

## Storage and format

- **Markdown file per card** (the "thick" layer, full five sections). Filename: `axis-difficulty-topic-NNN.md`, e.g. `A-starter-vector-001.md`, `B-intermediate-auto-001.md`, `D-advanced-coroutine-001.md`. `difficulty` is `starter`/`intermediate`/`advanced`, `topic` is one lowercase word, and `NNN` is a topic-local sequence: the next free number for that topic, independent of axis and difficulty (so `vector` owns `001`, `002`, …).
- **`index.yaml` is the catalog**: it maps each topic-local ID (`topic-NNN`, e.g. `vector-001`) to its current `file` and full `topic`, plus optional physical-card paths. Keep it in sync when a card's axis, difficulty, topic, or physical paths change; use the next free `NNN` for that topic.
- Optional YAML front matter: `axis`, `scenario`, `syntax`, `difficulty: starter/intermediate/advanced`, `status: draft/passed/retired`, `last_reviewed`. `difficulty` measures prerequisite depth, not axis: `starter` = first contact with the feature; `intermediate` = combines core mechanics; `advanced` = multiple prerequisites or systems-level edge cases. Enables filtering "not yet passed" and "due for review."
- Keep in a Git repo — commit history is evidence of the learning trajectory.
- **Physical flash cards** (the "thin" layer, daily review surface): 9×5.4 cm preferred over 4×7 cm (room for one short code line + one rule). Front = production prompt; back = thinnest correct answer; write the Markdown filename in the corner. Color/mark the corner by axis.
  - **Rule**: no physical card is made until the corresponding Markdown card's acceptance criteria are all checked. The physical card can only contain things you've already proven you can do; its only job is to keep them fresh.
  - Physical cards are for **active recall**, not re-reading. Front up → produce the answer → flip. Fail → back to the Markdown file.

## Anti-patterns to avoid

- Card-making as the activity. The Markdown five-section card is the real work; the physical card is just the daily-review surface.
- Re-reading cards instead of re-performing acceptance criteria.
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

## Example cards already written
- `shared_ptr` (Axis A + C, split into two cards)
- `auto` (Axis B)