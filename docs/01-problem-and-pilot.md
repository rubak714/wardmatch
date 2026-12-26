# 🧭 The problem, and a small pilot

> [!NOTE]
> Claude wrote this page as a first version. I still have to rewrite the problem in my own words.
> Until then, read it as a proposal.

**The user (fictional):** somebody in the purchasing department of a hospital. The wards send order lines
as free text. Five suppliers sell the same things under different names.

**The pain:** every line has to be translated into an article number. Most lines are easy and boring. A few
are dangerous, because a near miss looks right: 18G or 20G, sterile or not, latex or latex-free.

**What must not happen:** a wrong article that nobody notices. A question to the ward is much cheaper.

**One success criterion for the next exam,** which I [write myself](03-my-contribution.md): at least two of
three lines handled without a question, and no wrong article. The first exam had no criterion fixed in
advance. The rules got [one article wrong, the agent two more](04-debug-log.md).

## Left out on purpose

Stock, contracts, delivery times, clinical equivalence, and sending an order anywhere.

## How a real pilot could look

| Step | What to do | Stop if |
|---|---|---|
| 1 | take 200 old order lines, already matched by hand and without any patient data | the old matches are not reliable |
| 2 | run WardMatch next to the normal work, without ordering anything | more than 1 in 100 matches is wrong |
| 3 | read all questions it asked, and count the unnecessary ones | people ask back more than before |
| 4 | let one ward use it, a person approves every line | |

The time saved is unknown. It has to be measured in step 4, not promised here.
