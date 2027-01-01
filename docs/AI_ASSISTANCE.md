# 🤝 Who did what

I say this openly, so that nobody has to guess: Claude, an AI assistant, did the building. This page
separates what is mine, what is not, and what I still have to check.

| Part | Me | AI assistance | Tested by | Reviewed by me |
|---|---|---|---|---|
| Goal: a project that fits a real job in AI for hospital purchasing | chose it | | | yes, own choice |
| Idea: match messy ward lines to a catalogue | | Claude | | not yet |
| [Coding guidelines](../CLAUDE.md) for the assistant | chose them | the last part was added by Claude | | yes, own choice |
| Rule: say honestly who did what | set it | | | yes, own rule |
| Fictional price lists | | Claude | compared with [the truth](../data/truth.csv) | not yet |
| Test with [real texts](../data/README.md) from the FDA | allowed the download | Claude | stored in the repository | not yet |
| Python code, web page and tests | | Claude | automatic tests | not yet |
| Order lines and measurements | | Claude, on a cloud Linux computer | stored in [`eval/results`](../eval/results) | not yet |
| [Decisions](02-decisions.md), [debug log](04-debug-log.md) and the other texts | | Claude, first version | links are tested | not yet |
| `is_unusual()` and its tests | asked Claude to write it | Claude | automatic tests | not yet |
| [AI lessons](06-ai-lessons.md) and the [live page](https://rubak714.github.io/demo/wardmatch/) | asked for them | Claude | automatic tests, and a browser | not yet |
| [Three choices](07-my-decisions.md) | open | prepared the numbers | | |
| [My own exam and runs](03-my-contribution.md) | open | hints only | | |

"Not yet" is not modesty. It changes only when I have really read or run that part.

## Models inside the project

| Model | Job | License |
|---|---|---|
| [Qwen3 4B Instruct 2507](https://huggingface.co/Qwen/Qwen3-4B-Instruct-2507) | reads what the rules cannot | Apache 2.0 |
| [Qwen3 Embedding 0.6B](https://huggingface.co/Qwen/Qwen3-Embedding-0.6B) | search by meaning | Apache 2.0 |

Both run on the own computer with [Ollama](https://ollama.com). The general part of `CLAUDE.md` comes from
[andrej-karpathy-skills](https://github.com/multica-ai/andrej-karpathy-skills) (MIT license).
