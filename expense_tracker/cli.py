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
    args = build_parser().parse_args()

    if tools.saving_path.exists():
        tools.csv_load()
    else:
        print("Welcome to Expense Tracker! Let's set up your profile first.")
        while True:
            try:
                current_balance = int(input("Enter your current balance--[ON'DA']: "))
                budget_limit = int(input("Enter your spending budget limit--[ON'DA']: "))
                break
            except ValueError:
                print("Invalid input. Please enter numeric values only.")
        tools.new_user(current_balance, 0, budget_limit)



    tools.csv_save(tools.all_expenses.values())
    return 0
