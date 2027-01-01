# CLAUDE.md

Behavioral guidelines to reduce common LLM coding mistakes. Merge with project-specific instructions as needed.

**Tradeoff:** These guidelines bias toward caution over speed. For trivial tasks, use judgment.

## 1. Think Before Coding

**Don't assume. Don't hide confusion. Surface tradeoffs.**

Before implementing:
- State your assumptions explicitly. If uncertain, ask.
- If multiple interpretations exist, present them - don't pick silently.
- If a simpler approach exists, say so. Push back when warranted.
- If something is unclear, stop. Name what's confusing. Ask.

## 2. Simplicity First

**Minimum code that solves the problem. Nothing speculative.**

- No features beyond what was asked.
- No abstractions for single-use code.
- No "flexibility" or "configurability" that wasn't requested.
- No error handling for impossible scenarios.
- If you write 200 lines and it could be 50, rewrite it.

Ask yourself: "Would a senior engineer say this is overcomplicated?" If yes, simplify.

## 3. Surgical Changes

**Touch only what you must. Clean up only your own mess.**

When editing existing code:
- Don't "improve" adjacent code, comments, or formatting.
- Don't refactor things that aren't broken.
- Match existing style, even if you'd do it differently.
- If you notice unrelated dead code, mention it - don't delete it.

When your changes create orphans:
- Remove imports/variables/functions that YOUR changes made unused.
- Don't remove pre-existing dead code unless asked.

The test: Every changed line should trace directly to the user's request.

## 4. Goal-Driven Execution

**Define success criteria. Loop until verified.**

Transform tasks into verifiable goals:
- "Add validation" → "Write tests for invalid inputs, then make them pass"
- "Fix the bug" → "Write a test that reproduces it, then make it pass"
- "Refactor X" → "Ensure tests pass before and after"

For multi-step tasks, state a brief plan:
```
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Strong success criteria let you loop independently. Weak criteria ("make it work") require constant clarification.

---

**These guidelines are working if:** fewer unnecessary changes in diffs, fewer rewrites due to overcomplication, and clarifying questions come before implementation rather than after mistakes.

---

## This project

The guidelines above come from [andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) (MIT).

- Check a change with `ruff check . && ruff format --check . && pytest`, and in `web/` with `npm test && npm run build`. Commit the built page.
- The model may read, but never choose an article, convert a number or fill in a missing detail. Keep the checks in `Agent.accept`.
- "Almost the same" is a wrong match. An article that does not state a detail does not fit.
- `eval/test.csv` was run once. Do not tune on it and do not overwrite its results. A new claim needs new lines.
- Rubaiya learns from this code. Comments say why a part is there, in simple words and as "I". They never claim that
  Rubaiya typed the code.
- Never fill in `docs/07-my-decisions.md` or a line in `docs/03-my-contribution.md`. Only Rubaiya does.
- After a change to the rules or the price lists, build the live page again with `scripts/build_demo.py`.
- The catalogue is fictional. Say so wherever its numbers appear.
