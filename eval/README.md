# The exam

Two files with order lines the way a ward might write them, and what should happen to each.

| File | Lines | Purpose |
|---|---|---|
| `dev.csv` | 60 | looked at while building, so its results flatter the matcher |
| `test.csv` | 100 | written and committed before the matcher existed, and run at the end |

| Column | Meaning |
|---|---|
| `text` | the order line |
| `expect` | `match`: at least one article fits. `ask`: a detail is missing, a person has to ask. `none`: nobody sells it |
| `category`, `attributes` | what the line means. An article is a right match if it has all of these |
| `quantity` | `pieces=200` or `packs=3`, where the line says so |

Claude invented the lines. They imitate ward language, they do not come from a hospital.
