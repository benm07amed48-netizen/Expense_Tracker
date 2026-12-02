"""CLI entrypoint for the Expense Tracker app."""

import argparse
import pyfiglet
from  services import tools
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        usage=pyfiglet.figlet_format("\nExpenses tracker"),
        description="Control your expenses the best way ppossible ")
    return parser













def main() -> int:

    """
    Orchestrates the CLI application lifecycle, user initialization, command execution, and data persistence.

    Inputs:
        - None (reads command-line arguments via `build_parser().parse_args()` and interactive input for first-time setup).

    Outputs:
        - int: Process exit status code (`0` on successful execution, `1` if a handled `AppError` occurs).

    Behavior:
        - Parses CLI arguments first so `--help` and syntax validation run before any file I/O.
        - Loads existing records via `tools.csv_load()` if `tools.saving_path` exists; otherwise prompts for an initial balance (defaulting to `0` when left empty) and a positive monthly spending limit, then persists the new profile immediately.
        - Dispatches the selected command handler (`args.func(args)`), saves updated state via `tools.csv_save()`, and prints accumulated non-fatal alerts via `tools.warnings()`.
        - Catches `tools.AppError` exceptions, prints the error message without overwriting existing data, and exits with status `1`.
    """

    args = build_parser().parse_args()

    if tools.saving_path.exists():
        tools.csv_load()
    else:
        print("Welcome to Expense Tracker! Let's set up your profile first.")
        while True:
            try:
                current_balance = input("Enter your current balance--[IN 'DA' ]: ").strip()
                if current_balance:
                    current_balance=int(current_balance)
                else:
                    current_balance=0
                budget_limit = int(input("Enter your spending budget limit--[IN 'DA' ]: "))
                if budget_limit>0 and current_balance >=0: 
                    break
                else:
                    print("Invalid budget limit or current balance  ")
            except ValueError:
                print("Invalid input. Please enter numeric values only.")
        tools.new_user(current_balance, 0, budget_limit)
        tools.csv_save()
    
    try:
        args.func(args)
        tools.csv_save()
        tools.warnings()
    except tools.AppError as err:
        print(err)
        return 1
    return 0
