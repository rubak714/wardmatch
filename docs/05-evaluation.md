# 📊 Evaluation

![Four bars, one per way of matching. The numbers are in the table below](diagrams/results.svg)

## The exam

100 order lines that Claude wrote and [committed](../eval/test.csv) before the first line of the matcher
existed. 73 can be matched, 19 miss a detail or are not clear, and 8 ask for something that nobody sells.

An article counts as **right** if it has every detail that the line asks for. Everything else that is matched
automatically is **wrong**, also if it is only one size off. `data/truth.csv` holds what every fictional
article really is, and the matcher never reads it.

<!-- test:start -->
<table>
<tr><th width="280" align="left">Way</th><th width="140" align="left">Right, of 73</th><th width="140" align="left">Wrong</th><th width="140" align="left">Left to a person</th><th width="140" align="left">Slowest line</th></tr>
<tr><td>Similar letters</td><td>28</td><td>34</td><td>38</td><td>under 0.1 s</td></tr>
<tr><td>Similar meaning (embeddings)</td><td>33</td><td>55</td><td>12</td><td>0.3 s</td></tr>
<tr><td>Rules, then compare facts</td><td>66</td><td>1</td><td>33</td><td>under 0.1 s</td></tr>
<tr><td>Rules and agent, then compare facts</td><td>70</td><td>3</td><td>27</td><td>36.8 s</td></tr>
</table>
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
<table>
<tr><th width="280" align="left">Way</th><th width="140" align="left">Right, of 45</th><th width="140" align="left">Wrong</th><th width="140" align="left">Left to a person</th><th width="140" align="left">Slowest line</th></tr>
<tr><td>Similar letters</td><td>21</td><td>27</td><td>12</td><td>under 0.1 s</td></tr>
<tr><td>Similar meaning (embeddings)</td><td>26</td><td>25</td><td>9</td><td>0.3 s</td></tr>
<tr><td>Rules, then compare facts</td><td>45</td><td>0</td><td>15</td><td>under 0.1 s</td></tr>
<tr><td>Rules and agent, then compare facts</td><td>45</td><td>0</td><td>15</td><td>33.5 s</td></tr>
</table>
<!-- dev:end -->

## 🌍 Real product texts

The fictional catalogue is tidy, even with its mistakes. So the rules also had to read real texts from the
FDA's public device database, for example `GLOVE,SURG,SIGNATURE LTX,ESS,LTX,PF,6`. The FDA's own product code
is the answer key. There are ten kinds of products, and no company has more than six texts per code.

<table>
<tr><th width="280" align="left">Rules, on 660 unseen texts</th><th width="180" align="left">Right product</th><th width="180" align="left">Wrong product</th><th width="200" align="left">Not recognised</th></tr>
<tr><td>made for the fictional catalogue</td><td>421</td><td>37</td><td>202</td></tr>
<tr><td>improved with 660 other real texts</td><td>459</td><td>29</td><td>172</td></tr>
</table>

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
- **An exam counts once.** These are the results of the first run. The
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
