# The data

| File | What it is | License |
|---|---|---|
| `raw/*.csv` | price lists of five fictional suppliers, made by [`make_catalogue.py`](../scripts/make_catalogue.py) | MIT, like the code |
| `truth.csv` | what each fictional article really is. Only the evaluation and the tests read it | MIT, like the code |
| `real/gudid.json` | 1,320 real product texts from the FDA's device database (GUDID), without company names as a field | public domain, [CC0](https://open.fda.gov/license/) |

GTINs of the fictional articles start with 2. Such numbers are only used inside companies, so they cannot
belong to a real product.

The real texts come from [openFDA](https://open.fda.gov/apis/device/udi/), downloaded on 26 December 2026
with [`get_real_texts.py`](../scripts/get_real_texts.py). The FDA does not endorse this project, and the
texts are not checked for medical use.
