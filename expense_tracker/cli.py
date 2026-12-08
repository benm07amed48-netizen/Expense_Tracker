"""CLI entrypoint for the Expense Tracker app."""

import argparse ,pyfiglet ,datetime
from  services import tools
def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        formatter_class=argparse.RawDescriptionHelpFormatter,
        description=f"\n{pyfiglet.figlet_format("Expenses tracker")}\nControl your expenses the best way possible ")
    
    
    sub=parser.add_subparsers(
        dest="command",
        required=True,
        title="Command list : "
    )

    
    aadd=sub.add_parser(
        "add",aliases="a",)
    aadd.add_argument("--amount","-n",type=int,required=True)
    aadd.add_argument("--category",choices=["wants","needs","investments","income"],required=True)
    aadd.add_argument("--description",nargs="+",required=True)
    aadd.add_argument("--income","-i",action="store_true")

    
    uupdate=sub.add_parser(
        "update",aliases="u",)
    uupdate.add_argument("--id",required=True)
    uupdate.add_argument("--amount","-n",type=int)
    uupdate.add_argument("--category",choices=["wants","needs","investments","income"])
    uupdate.add_argument("--description",nargs="+")
    uupdate.add_argument("--income","-i",action="store_true")

    
    ddelete=sub.add_parser(
        "delete",aliases="d",)
    ddelete.add_argument("--id",required=True,nargs="+")
    
    
    llist=sub.add_parser(
        "list",aliases="l",)
    timing=llist.add_mutually_exclusive_group()
    timing.add_argument("--period",choices=["week","month","year"])
    timing.add_argument("--date",type=datetime.date.fromisoformat)
    llist.add_argument("--sort",choices=["amount","date"],default="date")
    llist.add_argument("--reverse","-r",dest="order",action="store_true")
    llist.add_argument("--category",choices=["wants","needs","investments","income"])


    cclear=sub.add_parser(
        "clear",aliases="c",)
    cclear.add_argument("--force","-f",action="store_false")


    bbudget=sub.add_parser(
        "budget",aliases="b",)
    bbudget.add_argument("--limit",type=int)


    eexport=sub.add_parser(
        "export",aliases="e",)
    eexport.add_argument("--dir","-d",required=True,nargs="*")
    timing=eexport.add_mutually_exclusive_group()
    timing.add_argument("--period",choices=["week","month","year"])
    timing.add_argument("--date",type=datetime.date.fromisoformat)
    eexport.add_argument("--sort",choices=["amount","date"],default="date")
    eexport.add_argument("--reverse","-r",dest="order",action="store_true")
    eexport.add_argument("--category",choices=["wants","needs","investments","income"])

    ssummary=sub.add_parser(
        "summary",aliases="s",)
    timing=ssummary.add_mutually_exclusive_group()
    timing.add_argument("--period",choices=["week","month","year"])
    timing.add_argument("--date",type=datetime.date.fromisoformat)
    ssummary.add_argument("--sort",choices=["amount","date"],default="date")
    ssummary.add_argument("--reverse","-r",dest="order",action="store_true")
    ssummary.add_argument("--category",choices=["wants","needs","investments","income"])
    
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
