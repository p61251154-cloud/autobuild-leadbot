"""Command line chat: python -m leadbot"""

from __future__ import annotations

import argparse

from .bot import LeadBot
from .storage import save_lead


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="AutoBuild-xAI real estate lead bot")
    ap.add_argument("--csv", default="leads.csv", help="where to save leads (default: leads.csv)")
    args = ap.parse_args(argv)

    bot = LeadBot()
    print("\n=== AutoBuild-xAI LeadBot (type 'exit' to quit) ===\n")
    print("Bot:", bot.greet())
    while not bot.finished:
        try:
            text = input("\nAap: ")
        except (EOFError, KeyboardInterrupt):
            print("\nBye!")
            return 0
        if text.strip().lower() in {"exit", "quit", "q"}:
            print("Bye!")
            return 0
        print("\nBot:", bot.reply(text))

    save_lead(bot.lead, args.csv)
    print(f"\n[Lead saved: {bot.lead.label} (score {bot.lead.score}) -> {args.csv}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
