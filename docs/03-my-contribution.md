# 🙋 My contribution and evidence

This page is almost empty, and that is correct. I fill in a line only after I have done it, with the date.
What Claude did is on the page [who did what](AI_ASSISTANCE.md).

| Part | Status | Evidence |
|---|---|---|
| Chose a real job ad for AI in hospital purchasing as the goal of this project | done, 26 December 2026 | this repository |
| Set the rules: honest credit, coding guidelines, evidence before claims | done, 26 December 2026 | [CLAUDE.md](../CLAUDE.md), [who did what](AI_ASSISTANCE.md) |
| Describe the problem in my own words | open | |
| Review the three [decisions](02-decisions.md) | open | |
| Explain `is_unusual()` and its tests without help | open | |
| Make the three choices in [my decisions](07-my-decisions.md) | open | |
| Write 30 new order lines and run the exam | open | |
| Run it on my own computer | open | |
| Record a walkthrough of two minutes | open | |

## 🐍 The function I want to explain

First I wanted to write this function myself. Then I asked Claude to write it, so that I can learn from it line by line.

**The gap:** somebody types `9999` instead of `99`. Before, WardMatch calculated the packs and said nothing.

**The function:** `is_unusual(packs, limit=20)` in [`wardmatch/match.py`](../wardmatch/match.py). Its tests are in
[`tests/test_my_core_logic.py`](../tests/test_my_core_logic.py). If it says yes, the line waits for a person.

**Questions I should be able to answer:** what happens exactly at the limit? Why does `None > 20` crash in Python? Why does the
program only ask, and not correct the number? Then I delete the function, write it again from memory, and run `pytest`.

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
