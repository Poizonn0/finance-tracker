from argparse import ArgumentParser
import sys
import tkinter as tk
from pathlib import Path

# Direct launch from the VS Code editor starts inside the package directory.
if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from finance_tracker.app import ExpenseTracker
from finance_tracker.config import FILE_NAME


def main():
    parser = ArgumentParser(description="Finance Tracker")
    parser.add_argument("--data", type=Path, default=FILE_NAME, help="Путь к JSON-файлу с операциями")
    args = parser.parse_args()

    root = tk.Tk()
    ExpenseTracker(root, args.data)
    root.mainloop()


if __name__ == "__main__":
    main()
