# 🙋 My contribution and evidence

This page is almost empty, and that is correct. I fill in a line only after I have done it, with the date.
What Claude did is on the page [who did what](AI_ASSISTANCE.md).

| Part | Status | Evidence |
|---|---|---|
| Chose a real job ad for AI in hospital purchasing as the goal of this project | done, 26 December 2026 | this repository |
| Set the rules: honest credit, coding guidelines, evidence before claims | done, 26 December 2026 | [CLAUDE.md](../CLAUDE.md), [who did what](AI_ASSISTANCE.md) |
| Describe the problem in my own words | open | |
| Review the three [decisions](02-decisions.md) | open | |
| Write one core function and two tests myself | open | |
| Write 30 new order lines and run the exam | open | |
| Run it on my own computer | open | |
| Record a walkthrough of two minutes | open | |

## 🐍 The function I want to write myself

**The gap:** somebody types `9999` instead of `99`. Today WardMatch would calculate the packs and say nothing.

**The function:** `is_unusual(packs, limit=20)` in `wardmatch/match.py`. It returns `True` if a line asks for
more packs than the limit, and `False` if not. If the line names no quantity, `packs` is `None`.

**Two tests,** in `tests/test_my_core_logic.py`:

1. a normal and a huge number of packs
2. a line without a quantity

**Questions to answer before I write it:** what happens exactly at the limit? Why does `None > 20` crash in
Python? Then I change one requirement: every product gets its own limit.

There is no solution in this repository.

## 📝 The exam I want to write myself

Claude wrote the rules and the exam. That is a weak point, because the same mind knows both. So I write 30
order lines without looking at the rules, in the format of [`eval/test.csv`](../eval/test.csv), and note
the expected answer before I run anything.

## 🗂️ Card for each milestone

```text
Date and milestone:
The problem I chose:
My decision and why (alternative considered):
Function or test I wrote myself:
What AI helped with:
Command I ran:
Expected and observed output:
What failed or surprised me:
What I changed and why:
Measurements and number of cases:
Link to commit, CI run or screenshot:
What I can now explain without AI:
What I still need to learn:
```
