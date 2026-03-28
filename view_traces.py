"""
View Nova Act Traces
====================
Lists all HTML trace files from the logs directory and opens them
in your default browser so you can see step-by-step screenshots
of what the agent did.

Usage:
    python view_traces.py          # list all traces
    python view_traces.py --latest # open the most recent trace
    python view_traces.py --all    # open all traces in browser
"""

import os
import sys
import webbrowser
import glob

LOGS_DIR = os.path.join(os.path.dirname(__file__), "logs")


def get_traces() -> list[str]:
    """Find all HTML trace files sorted by modification time (newest first)."""
    pattern = os.path.join(LOGS_DIR, "**", "*.html")
    files = glob.glob(pattern, recursive=True)
    files.sort(key=os.path.getmtime, reverse=True)
    return files


def main():
    traces = get_traces()

    if not traces:
        print("No trace files found in logs/")
        print("Run news_curator.py first to generate traces.")
        return

    print(f"\nFound {len(traces)} trace file(s):\n")
    for i, path in enumerate(traces, 1):
        name = os.path.basename(path)
        session = os.path.basename(os.path.dirname(path))[:8]
        mtime = os.path.getmtime(path)
        from datetime import datetime
        time_str = datetime.fromtimestamp(mtime).strftime("%Y-%m-%d %H:%M:%S")
        print(f"  {i}. [{time_str}] {session}.../{name}")

    flag = sys.argv[1] if len(sys.argv) > 1 else None

    if flag == "--latest":
        print(f"\nOpening latest trace in browser...")
        webbrowser.open(f"file://{traces[0]}")
    elif flag == "--all":
        print(f"\nOpening all {len(traces)} traces in browser...")
        for t in traces:
            webbrowser.open(f"file://{t}")
    else:
        print(f"\nUsage:")
        print(f"  python view_traces.py --latest   Open most recent trace")
        print(f"  python view_traces.py --all      Open all traces")
        print(f"\nOr open any file above directly in your browser.")


if __name__ == "__main__":
    main()
