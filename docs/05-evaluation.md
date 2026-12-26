# 📊 Evaluation

![Four bars, one per way of matching. The numbers are in the table below](diagrams/results.svg)

## The exam

100 order lines that Claude wrote and [committed](../eval/test.csv) before the first line of the matcher
existed. 73 can be matched, 19 miss a detail or are not clear, and 8 ask for something that nobody sells.

An article counts as **right** if it has every detail that the line asks for. Everything else that is matched
automatically is **wrong**, also if it is only one size off. `data/truth.csv` holds what every fictional
article really is, and the matcher never reads it.

<!-- test:start -->
| Way | Right article, of 73 | Wrong article | Left to a person | Slowest line |
|---|---|---|---|---|
| Similar letters | 28 | 34 | 38 | under 0.1 s |
| Similar meaning (embeddings) | 33 | 55 | 12 | 0.3 s |
| Rules, then compare facts | 66 | 1 | 33 | under 0.1 s |
| Rules and agent, then compare facts | 70 | 3 | 27 | 36.8 s |
<!-- test:end -->

<!-- facts:start -->
- **The agent is a mixed gain.** It read the 26 lines that the rules could not finish. 4 more were right, and 2 more were wrong. So the review desk never calls its matches ready: a person has to check them.
- **Similar meaning cannot see details.** With only 3 mistakes allowed, it would match 0 lines, even with the best possible cut-off.
- **The number of packs** was right in 26 of 26 matched lines that name a quantity.
- **Time:** the rules need no measurable time. The agent took 15 s for a typical line.
<!-- facts:end -->

The two similarity ways return their single best article. Below a cut-off they stay silent. The cut-off that
handles the most lines of `dev.csv` correctly is used. *Similar letters* is `token_set_ratio` from RapidFuzz.

## The lines used for building

These 60 lines were looked at while the rules were written, so the good result says little.

<!-- dev:start -->
| Way | Right article, of 45 | Wrong article | Left to a person | Slowest line |
|---|---|---|---|---|
| Similar letters | 21 | 27 | 12 | under 0.1 s |
| Similar meaning (embeddings) | 26 | 25 | 9 | 0.3 s |
| Rules, then compare facts | 45 | 0 | 15 | under 0.1 s |
| Rules and agent, then compare facts | 45 | 0 | 15 | 35.0 s |
<!-- dev:end -->

## 🌍 Real product texts

The fictional catalogue is tidy, even with its mistakes. So the rules also had to read real texts from the
FDA's public device database, for example `GLOVE,SURG,SIGNATURE LTX,ESS,LTX,PF,6`. The FDA's own product code
is the answer key. There are ten kinds of products, and no company has more than six texts per code.

| 660 unseen texts | Right product | Wrong product | Not recognised |
|---|---|---|---|
| rules made for the fictional catalogue | 421 | 37 | 202 |
| after improving them with 660 other texts | 459 | 29 | 172 |

- **Six of ten was the honest start.** The worst mistake was reading surgical gloves as examination gloves,
  because the rules expected the words in one order.
- **Some of the "wrong" ones are not.** The code is coarse: `Blunt Fill Needle` is registered as a syringe,
  and `BANDAGE,GAUZE` as gauze. Some texts name no product at all, like `Pink, 50/box`.
- **Only the kind of product was tested,** not every size. American texts, not German ones.
- The agent was not used here.

```bash
python scripts/try_real_texts.py unseen
```

## 🚧 What these numbers do not show

- **One author.** Claude invented the catalogue, wrote the order lines and wrote the rules. The lines came
  first, but the same knowledge is in all three. Real wards write stranger things, so real numbers will be
  lower. That is why [an exam by another person](03-my-contribution.md) is the next step.
- **100 lines are few.** One or three wrong articles can be luck, in both directions.
- **An exam counts once.** These are the results of the first run. Two of the
  [three mistakes](04-debug-log.md) are fixed now, so running `wardmatch eval test` again would flatter the
  matcher and overwrite the record.
- **No clinical judgement.** Which details matter is a guess, written down in
  [`attributes.py`](../wardmatch/attributes.py).
- All times come from one cloud computer with 4 CPU cores and no graphics card. The models came from Docker
  Hub, because ollama.com could not be reached from there, so `ollama pull` itself was not tested.

## Repeat it

```bash
pip install -e ".[dev]"
wardmatch eval dev --agent       # a few minutes on 4 CPU cores
```
