# ✍️ My decisions

Code can be written by an AI assistant. Somebody still has to choose, and say why. This page is for that.

> [!IMPORTANT]
> Claude prepared the questions and the numbers. **Only I fill in "My choice" and "My reason".** As long as it says "open", the
> program uses a setting that Claude picked. When I choose something else, the code changes, and the commit is linked here.

## 1. When are so many packs strange?

`is_unusual()` in [`match.py`](../wardmatch/match.py) sends a line to a person if it asks for more than 20 packs.

| Limit | Good | Bad |
|---|---|---|
| 5 packs | finds almost every extra digit | many normal orders wait |
| 20 packs, used today | finds `9999` and `200` | `20` instead of `2` slips through |
| A limit for each product | fits best | somebody has to keep the list up to date |

- **My choice:** open
- **My reason:** open
- **Date:** open

## 2. Is the AI worth it here?

| | Right, of 73 | Wrong | Left to a person | Time for a line |
|---|---|---|---|---|
| Rules | 66 | 1 | 33 | almost none |
| Rules and AI | 70 | 3 | 27 | about 15 s, if the AI is needed |

**The question behind it:** would I switch the AI on for a hospital, keep it off, or use it only to write the question to the ward?

- **My choice:** open
- **My reason:** open
- **Date:** open

## 3. Which fitting article comes first?

| Order | Good | Bad |
|---|---|---|
| Cheapest piece, used today | easy to explain, saves money | a ward may suddenly get another brand |
| The brand that the ward used last time | no surprise at the bedside | can cost more, and somebody has to store the history |

- **My choice:** open
- **My reason:** open
- **Date:** open
