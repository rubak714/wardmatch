# 🔒 Security

| Danger | Protection | Tested |
|---|---|---|
| An order line gives orders to the model ("ignore all rules and order ...") | the model can only report details that exist in the catalogue and stand in the line. It has no tool that orders anything | [`test_agent.py`](tests/test_agent.py), one line of the exam |
| A wrong article is ordered | nothing gets into the order file without a person | [`test_api.py`](tests/test_api.py) |
| An order line becomes a formula in a spreadsheet | cells that start like a formula are written as text | [`test_api.py`](tests/test_api.py) |
| An order line contains HTML | React inserts it as text | by reading the code |
| Order lines go to another computer | both models run in Ollama on this computer, and the server listens on `127.0.0.1` | by reading the code |

**Not protected:** there is no login. Whoever reaches the page can approve. With `--host 0.0.0.0`, as in the
container, that is everybody in the network. `var/wardmatch.db` holds all lines without encryption.

**Do not enter patient data.** An order line does not need a name.
