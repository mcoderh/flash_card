#!/usr/bin/env python3
"""Generate an interactive true/false quiz page from the vector JSON quiz.

Usage:
    python3 tools/make_true_false_html.py
    python3 tools/make_true_false_html.py --input path/to/quiz.json --output path/to/page.html
"""

from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_INPUT = ROOT / "exercises" / "vector" / "true_false.json"
DEFAULT_OUTPUT = ROOT / "output" / "vector-true-false.html"


def load_quiz(path: Path) -> dict[str, Any]:
    data = json.loads(path.read_text())
    questions = data.get("questions")
    if not isinstance(questions, list) or not questions:
        raise SystemExit(f"{path}: missing non-empty questions array")

    seen: set[int] = set()
    for expected, item in enumerate(questions, start=1):
        if not isinstance(item, dict):
            raise SystemExit(f"{path}: question {expected} is not an object")
        qid = item.get("id")
        if not isinstance(qid, int) or qid in seen:
            raise SystemExit(f"{path}: invalid or duplicate id at position {expected}")
        seen.add(qid)
        if not isinstance(item.get("question"), str) or not item["question"].strip():
            raise SystemExit(f"{path}: question {qid} has no question text")
        if not isinstance(item.get("answer"), bool):
            raise SystemExit(f"{path}: question {qid} answer must be true/false")
        if not isinstance(item.get("explanation"), str) or not item["explanation"].strip():
            raise SystemExit(f"{path}: question {qid} has no explanation")
    return data


def render_page(data: dict[str, Any], source: str) -> str:
    topic = str(data.get("topic", "Quiz"))
    questions = data["questions"]
    total = len(questions)

    cards = []
    for item in questions:
        qid = item["id"]
        is_true = "true" if item["answer"] else "false"
        cards.append(
            f"""      <article class="question" data-correct="{is_true}">
        <div class="question-head">
          <span class="qid">{qid}</span>
          <p class="statement">{html.escape(item["question"])}</p>
        </div>
        <div class="choices" role="group" aria-label="Question {qid}">
          <button type="button" class="choice true" data-choice="true">True</button>
          <button type="button" class="choice false" data-choice="false">False</button>
        </div>
        <div class="feedback" hidden aria-live="polite">
          <p class="verdict"></p>
          <p class="explanation">{html.escape(item["explanation"])}</p>
        </div>
      </article>"""
        )

    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(topic)} — True/False</title>
<style>
  :root {{
    --ink: #171717;
    --muted: #5c6370;
    --line: #d7dbe0;
    --bg: #f4f5f7;
    --card: #ffffff;
    --accent: #1f6feb;
    --good: #1a7f37;
    --bad: #cf222e;
    --good-bg: #e8f5ec;
    --bad-bg: #fdecee;
  }}

  * {{ box-sizing: border-box; }}
  body {{
    margin: 0;
    background: var(--bg);
    color: var(--ink);
    font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
    line-height: 1.45;
  }}

  .wrap {{
    width: min(960px, calc(100% - 32px));
    margin: 0 auto;
    padding: 28px 0 64px;
  }}

  .hero {{
    margin-bottom: 20px;
  }}

  .eyebrow {{
    margin: 0 0 4px;
    color: var(--muted);
    font-size: 12px;
    letter-spacing: .12em;
    text-transform: uppercase;
    font-weight: 700;
  }}

  h1 {{
    margin: 0 0 8px;
    font-size: clamp(26px, 5vw, 42px);
    line-height: 1.1;
  }}

  .intro {{
    margin: 0;
    color: var(--muted);
    max-width: 70ch;
  }}

  .toolbar {{
    position: sticky;
    top: 0;
    z-index: 5;
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    gap: 12px;
    margin: 18px 0;
    padding: 12px 14px;
    background: rgba(255,255,255,.94);
    border: 1px solid var(--line);
    border-radius: 10px;
    backdrop-filter: blur(6px);
  }}

  .score {{
    font-weight: 700;
  }}

  .progress {{
    flex: 1 1 180px;
    height: 8px;
    background: #e6e8eb;
    border-radius: 999px;
    overflow: hidden;
  }}

  .progress span {{
    display: block;
    width: 0;
    height: 100%;
    background: var(--accent);
    transition: width .2s ease;
  }}

  button {{
    font: inherit;
    cursor: pointer;
  }}

  .reset {{
    padding: 8px 12px;
    border: 1px solid var(--line);
    border-radius: 8px;
    background: #fff;
    color: var(--ink);
  }}

  .questions {{
    display: grid;
    gap: 14px;
  }}

  .question {{
    padding: 16px 18px;
    background: var(--card);
    border: 1px solid var(--line);
    border-radius: 12px;
  }}

  .question.correct {{
    border-color: #8fd19e;
    background: var(--good-bg);
  }}

  .question.wrong {{
    border-color: #f1aeb5;
    background: var(--bad-bg);
  }}

  .question-head {{
    display: grid;
    grid-template-columns: 2.6rem 1fr;
    gap: 10px;
    align-items: start;
  }}

  .qid {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 2.1rem;
    height: 2.1rem;
    border-radius: 50%;
    background: #eef1f5;
    color: var(--muted);
    font: 700 12px/1 ui-monospace, SFMono-Regular, Menlo, monospace;
  }}

  .statement {{
    margin: 3px 0 0;
    font-size: 16px;
  }}

  .choices {{
    display: flex;
    gap: 10px;
    margin: 14px 0 0 3.6rem;
  }}

  .choice {{
    min-width: 92px;
    padding: 9px 14px;
    border: 1px solid var(--line);
    border-radius: 8px;
    background: #fff;
    color: var(--ink);
    font-weight: 700;
  }}

  .choice:hover:not(:disabled) {{
    border-color: var(--accent);
    color: var(--accent);
  }}

  .choice:disabled {{
    cursor: default;
    opacity: .7;
  }}

  .choice.correct {{
    border-color: var(--good);
    background: #dafbe1;
    color: var(--good);
    opacity: 1;
  }}

  .choice.wrong {{
    border-color: var(--bad);
    background: #ffebe9;
    color: var(--bad);
    opacity: 1;
  }}

  .feedback {{
    margin: 14px 0 0 3.6rem;
    padding-top: 12px;
    border-top: 1px dashed var(--line);
  }}

  .verdict {{
    margin: 0 0 4px;
    font-weight: 700;
  }}

  .practice .correct .verdict {{ color: var(--good); }}
  .practice .wrong .verdict {{ color: var(--bad); }}

  .explanation {{
    margin: 0;
    color: #333;
  }}

  .footer {{
    margin-top: 28px;
    color: var(--muted);
    font-size: 13px;
  }}

  @media (max-width: 560px) {{
    .choices, .feedback {{ margin-left: 0; }}
    .question-head {{ grid-template-columns: 2.2rem 1fr; }}
  }}

  @media print {{
    body {{ background: #fff; }}
    .wrap {{ width: auto; max-width: none; padding: 0; }}
    .toolbar {{ display: none; }}
    .question {{ break-inside: avoid; page-break-inside: avoid; }}
    .choice {{ display: none; }}
    .feedback[hidden] {{ display: none; }}
  }}
</style>
</head>
<body>
  <main class="wrap practice">
    <header class="hero">
      <p class="eyebrow">C++ Flash Card · True/False</p>
      <h1>{html.escape(topic)}</h1>
      <p class="intro">Choose True or False. The explanation appears immediately after your answer.</p>
    </header>

    <div class="toolbar no-print" aria-label="Quiz status">
      <span class="score"><span id="score">0</span> / {total} correct</span>
      <span class="progress" aria-hidden="true"><span id="progress"></span></span>
      <span><span id="answered">0</span> / {total} answered</span>
      <button type="button" class="reset" id="reset">Reset</button>
    </div>

    <section class="questions" id="questions">
{chr(10).join(cards)}
    </section>

    <p class="footer">Source: {html.escape(source)} · {total} questions</p>
  </main>

<script>
(() => {{
  const total = {total};
  let answered = 0;
  let correct = 0;

  const score = document.getElementById('score');
  const answeredEl = document.getElementById('answered');
  const progress = document.getElementById('progress');
  const reset = document.getElementById('reset');

  document.querySelectorAll('.question').forEach((question) => {{
    const expected = question.dataset.correct;
    const choices = question.querySelectorAll('.choice');
    const feedback = question.querySelector('.feedback');
    const verdict = question.querySelector('.verdict');
    const explanation = question.querySelector('.explanation');

    choices.forEach((button) => {{
      button.addEventListener('click', () => {{
        if (question.dataset.answered === 'yes') return;
        question.dataset.answered = 'yes';

        const selected = button.dataset.choice;
        const isCorrect = selected === expected;
        question.classList.add(isCorrect ? 'correct' : 'wrong');

        choices.forEach((choice) => {{
          choice.disabled = true;
          if (choice.dataset.choice === expected) choice.classList.add('correct');
          if (choice.dataset.choice === selected && !isCorrect) choice.classList.add('wrong');
        }});

        verdict.textContent = isCorrect
          ? 'Correct.'
          : 'Incorrect. The answer is ' + (expected === 'true' ? 'True.' : 'False.');
        feedback.hidden = false;

        answered += 1;
        if (isCorrect) correct += 1;
        answeredEl.textContent = String(answered);
        score.textContent = String(correct);
        progress.style.width = (answered / total * 100) + '%';

        if (answered === total) {{
          verdict.textContent += ' Quiz complete: ' + correct + '/' + total + '.';
        }}
      }});
    }});
  }});

  reset.addEventListener('click', () => location.reload());
}})();
</script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()

    data = load_quiz(args.input)
    html_doc = render_page(data, str(args.input.relative_to(ROOT)) if args.input.is_relative_to(ROOT) else str(args.input))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(html_doc, encoding="utf-8")
    print(f"wrote {args.output} ({len(data['questions'])} questions)")


if __name__ == "__main__":
    main()
