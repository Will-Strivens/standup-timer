#!/usr/bin/env python3
"""Daily Standup Timer — runs each person through a countdown with progress bar."""

import sys
import time
import argparse
from datetime import datetime


def beep():
    sys.stdout.write("\a")
    sys.stdout.flush()


def clear_line():
    sys.stdout.write("\r\033[K")
    sys.stdout.flush()


BAR_WIDTH = 30
COLORS = {
    "green":  "\033[92m",
    "yellow": "\033[93m",
    "red":    "\033[91m",
    "bold":   "\033[1m",
    "reset":  "\033[0m",
}

def color(text, *keys):
    return "".join(COLORS[k] for k in keys) + text + COLORS["reset"]


def bar(elapsed, total):
    filled = int(BAR_WIDTH * elapsed / total)
    remaining = BAR_WIDTH - filled
    pct = elapsed / total
    c = "green" if pct < 0.6 else "yellow" if pct < 0.85 else "red"
    return color("█" * filled, c) + color("░" * remaining, "reset")


def run_person(name, seconds):
    print(f"\n  {color(name, 'bold')}  —  {seconds}s")
    start = time.time()
    overtime = False

    while True:
        elapsed = time.time() - start
        remaining = seconds - elapsed

        if remaining > 0:
            b = bar(elapsed, seconds)
            mins, secs = divmod(int(remaining), 60)
            timer = f"{mins}:{secs:02d}" if mins else f"   {secs}s"
            clear_line()
            sys.stdout.write(f"  [{b}]  {timer}  (enter to skip)")
            sys.stdout.flush()
        else:
            if not overtime:
                beep()
                overtime = True
            over = int(elapsed - seconds)
            clear_line()
            sys.stdout.write(color(f"  TIME UP  +{over}s over  (enter to continue)", "red"))
            sys.stdout.flush()

        # Non-blocking key check via select
        import select
        r, _, _ = select.select([sys.stdin], [], [], 0.2)
        if r:
            sys.stdin.readline()
            break

    clear_line()
    actual = time.time() - start
    return actual


def main():
    parser = argparse.ArgumentParser(description="Daily Standup Timer")
    parser.add_argument("names", nargs="*", help="Participant names")
    parser.add_argument("-t", "--time", type=int, default=90, help="Seconds per person (default: 90)")
    args = parser.parse_args()

    names = args.names
    if not names:
        raw = input("Enter participant names (comma-separated): ")
        names = [n.strip() for n in raw.split(",") if n.strip()]

    if not names:
        print("No participants — exiting.")
        return

    secs = args.time
    print(color(f"\n  STANDUP  ·  {len(names)} people  ·  {secs}s each  ·  {datetime.now():%H:%M}", "bold"))
    print("  " + "─" * 50)

    log = []
    session_start = time.time()

    for name in names:
        actual = run_person(name, secs)
        over = max(0, actual - secs)
        status = color("✓", "green") if over == 0 else color(f"⚠ +{int(over)}s", "yellow" if over < 30 else "red")
        print(f"  {status}  {name}  ({int(actual)}s used)")
        log.append((name, actual, over))

    total = time.time() - session_start
    print(color("\n  SUMMARY", "bold"))
    print("  " + "─" * 50)
    for name, actual, over in log:
        bar_used = int(20 * min(actual / secs, 1.5))
        over_str = f"  +{int(over)}s OVER" if over > 0 else ""
        print(f"  {name:<20} {int(actual):>3}s{over_str}")
    print("  " + "─" * 50)
    print(f"  Total meeting time: {int(total)}s  ({total/60:.1f} min)\n")


if __name__ == "__main__":
    main()
