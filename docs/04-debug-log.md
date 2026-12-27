# 🐞 Debug log

Ten real mistakes of this project from 26 and 27 December 2026, in the order they were found. Claude found and
fixed them, and wrote this page. My own entries come below, when I have some.

| # | What it looked like | What it really was | Found by | What changed |
|---|---|---|---|---|
| 1 | "ohne Zuspritzport" (without port) had no port detail at all | the rule for "port" also fitted the end of "ohne Zuspritzport", so the text said yes and no | comparing every article with [the truth](../data/truth.csv) | a word that has been read is no longer available to other rules |
| 2 | needles without a gauge | in "20 G 40 mm", "G 40" was read as a second size | the same comparison | the same fix |
| 3 | the agent answered, but the answer could not be used | the small model mixed up the fields of the tool | reading the raw answers | the tools are now a JSON schema for each line, so a broken answer cannot be written |
| 4 | "Kompressen 10x10" became unsterile | the model invented it, and gave "Kompressen 10x10" as proof | reading the raw answers | one piece of the line proves one detail only |
| 5 | "2x2 inch" became 10x10 cm | the rules read inches as centimetres, then the model converted wrongly. 2x2 inch are 5x5 cm | an extra line, typed for fun | the rules leave inches alone, and the agent may not change a number |
| 6 | a syringe with Luer lock for "slip tip" | the rules knew "Luer slip" but not "slip tip", and ignored it silently | the exam | see below |
| 7 | "Spritzen, die großen" (the big ones) became 10 ml | the agent estimated, and "großen" is really in the line | the exam | a number must stand in the line |
| 8 | "Katheter CH 14" became a suction catheter | the agent guessed the kind of product | the exam | solved one day later: the agent must name the word for the product, and a word that fits several products does not count. A person still checks every match that the agent has read |
| 9 | `Gloves, Surgical, Latex` became examination gloves | the rules expected "surgical glove" in this order | 660 real texts from the FDA | the order does not matter any more |
| 10 | "Venflon 20G mit Port" was suddenly "not in the catalogue" | the fix for number 8 asked for the word before the product. The model avoided the question and called everything "other" | trying the old and the new version on the same lines | the model names the product first, then the word |

## 🔍 Number 6, the quiet one

The line was `10 cc syringe slip tip 4 packs`. The rules read 10 ml and four packs, and that is enough for a
syringe. The words "slip tip" had no influence, and nobody was told. So the cheapest 10 ml syringe was
offered, and it had the wrong tip.

The missing word was fixed in a minute. The real defect is the silence: **a rule that does not understand a
word must say so.** The review desk now shows every word that had no influence:

```text
$ wardmatch match --rules "10 ml syringe hellblau"
MATCH  14 fitting articles from 5 suppliers.  (read by: rules)
  volume in ml: 10  because it says '10 ml'
  not used: hellblau
```

It is only a hint, a person still has to look at it. The results in the README are from **before** this
fix, because an exam counts only once.

## 🙋 My own entries

None yet.
