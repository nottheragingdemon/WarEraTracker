"""Checks on the balances typed on the Settings page, kept apart from Streamlit so they can be tested.

A wrong number there skews every estimate, so an entry that looks like a typo is refused (a large change can be confirmed).
Open sell orders may exceed the balance (the game takes them out of the account, so a balance read afterwards is smaller), so they are not capped by it.
"""
MAX_BALANCE = 1_000_000_000   # oil or paper above this is treated as a typo
BIG_CHANGE = 10               # a new reading this many times or more above or below the previous one needs confirming
MIN_FOR_CHANGE = 1000         # changes are only judged when the previous reading was at least this big (small stocks swing a lot)


def stock_problems(entered, cur, confirm_big=False, max_balance=MAX_BALANCE, big=BIG_CHANGE, min_prev=MIN_FOR_CHANGE):
    """entered: {country: (oil, paper, sell_oil, sell_paper)}; cur: {country: {"oil", "paper", ...}} as saved. Returns a list of problems (empty = fine)."""
    out = []
    for h, (oil, paper, sell_oil, sell_paper) in entered.items():
        if oil is None and paper is None:
            continue
        if oil is None or paper is None:
            out.append(f"{h}: fill in both oil and paper (or neither).")
            continue
        for label, v in (("oil", oil), ("paper", paper), ("oil on open sell orders", sell_oil), ("paper on open sell orders", sell_paper)):
            if v is not None and v > max_balance:
                out.append(f"{h}: {label} {v:,} is above {max_balance:,}, which looks like a typo.")
        old = cur.get(h) or {}
        if not confirm_big:
            for label, v, prev in (("oil", oil, old.get("oil")), ("paper", paper, old.get("paper"))):
                if prev and prev >= min_prev and v is not None and (v >= prev * big or v * big <= prev):
                    out.append(f"{h}: {label} went from {int(prev):,} to {int(v):,} ({big}x or more). Tick \"Confirm large changes\" if that is right.")
    return out
