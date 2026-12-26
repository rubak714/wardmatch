"""The wardmatch command."""

import argparse
import sys

from . import models
from .match import LABELS


def check(args):
    missing = models.missing()
    if missing is None:
        sys.exit("Ollama does not answer. Start it, or work with the rules alone.")
    if missing:
        sys.exit("\n".join(f"Missing model. Run: ollama pull {m}" for m in missing))
    print("Ollama is running, and both models are there.")


def clean(args):
    from .clean import load

    articles, report = load()
    for what, number in report.items():
        print(f"{number:6}  {what}")
    print("\nPlease ask the suppliers for these details:")
    for a in articles:
        if a.missing:
            print(f"  {a.id:16} {a.text}: {', '.join(LABELS[m] for m in a.missing)}")


def match(args):
    from .desk import Desk

    result = Desk(with_models=not args.rules).solve(args.line)
    print(f"{result['outcome'].upper()}  {result['message']}  (read by: {result['read_by']})")
    for d in result["details"]:
        print(f"  {d['label']}: {d['value']}  because it says {d['quote']!r}")
    if result["unused"]:
        print(f"  not used: {', '.join(result['unused'])}")
    for o in result["offers"][:5]:
        packs = f"{o['packs']} x " if o["packs"] else ""
        price = f"{o['pack']} per pack, {o['piece_price']:.3f} EUR each"
        print(f"  {packs}{o['id']}  {o['text']}, {price}")


def evaluate(args):
    from .desk import Desk
    from .evaluate import run

    desk = Desk()
    if args.agent and not desk.agent:
        sys.exit("The agent needs Ollama and both models. See: wardmatch check")
    run(args.exam, desk.articles, desk.search.vectors, desk.agent if args.agent else None)


def serve(args):
    import uvicorn

    from .api import create_app

    uvicorn.run(create_app(), host=args.host, port=args.port)


def main():
    parser = argparse.ArgumentParser(prog="wardmatch", description=__doc__)
    commands = parser.add_subparsers(required=True)

    def command(name, function, help):
        p = commands.add_parser(name, help=help)
        p.set_defaults(run=function)
        return p

    command("check", check, "is Ollama running, are both models there?")
    command("clean", clean, "read the price lists and report what is wrong with them")
    p = command("match", match, "match one order line")
    p.add_argument("line")
    p.add_argument("--rules", action="store_true", help="without the models")
    p = command("eval", evaluate, "run the exam")
    p.add_argument("exam", choices=["dev", "test"])
    p.add_argument("--agent", action="store_true", help="also with the agent, takes minutes")
    p = command("serve", serve, "start the review desk")
    p.add_argument("--host", default="127.0.0.1")
    p.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    args.run(args)
