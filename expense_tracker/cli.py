"""CLI entrypoint for the Expense Tracker app."""

import argparse ,pyfiglet ,datetime
from expense_tracker.services import tools


def display(details:int,style:str,boxes) -> None :
    if style =="table":
        if not boxes:
            print(f"{'ID':<11} {'Amount':<9} {'Category':<14} {'Date':<13} {'Description'}")
            print(f"{'-'*11} {'-'*9} {'-'*14} {'-'*13} {'-'*20}")
            print("                         No records found.")
            return
        n= max([len(str(x._amount)) for x in boxes]) + 3 
        n= n if n>=9 else 9
        if details==0:
            print(f"{'ID':<11} {'Description'}")
            print(f"{'-'*11} {'-'*20}")
            for box in boxes:
                print(f"{box._expense_id:<11} {box._description}")
        elif details==1:
            print(f"{'ID':<11} {'Amount':<{n}} {'Description'}")
            print(f"{'-'*11} {'-'*n} {'-'*20}")
            for box in boxes :
                print(f"{box._expense_id:<11} {box._amount:<{n}} {box._description}")
        elif details>1:
            print(f"{'ID':<11} {'Amount':<{n}} {'Category':<14} {'Date':<13} {'Description'}")
            print(f"{'-'*11} {'-'*n} {'-'*14} {'-'*13} {'-'*20}")
            for box in boxes:
                print(f"{box._expense_id:<11} {box._amount:<{n}} {box._category:<14} {box._date!s:<13} {box._description}")
    elif style =="block":
        box=boxes
        if details==0:
            print("─" * 30)
            print(f"ID          : {box._expense_id}")
            print(f"Description : {box._description}")
            print("─" * 30)
        elif details==1:
            print("─" * 30)
            print(f"ID          : {box._expense_id}")
            print(f"Description : {box._description}")
            print(f"Amount      : {box._amount}")
            print("─" * 30)
        elif details>1:
            print("─" * 30)
            print(f"ID          : {box._expense_id}")
            print(f"Description : {box._description}")
            print(f"Amount      : {box._amount}")
            print(f"Category    : {box._category}")
            print(f"Date        : {box._date}")
            print("─" * 30)
    elif style =="tree":
        box=boxes
        if details==0:
            print(f"● [{box._expense_id}] {box._description}")
        elif details==1:
            print(f"● [{box._expense_id}] {box._description}")
            print(f"  └── Amount   : {box._amount}")
        elif details>1:
            print(f"● [{box._expense_id}] {box._description}")
            print(f"  ├── Amount   : {box._amount}")
            print(f"  ├── Category : {box._category}")
            print(f"  └── Date     : {box._date}")

###########################################################################################################""# Remove the zero expense acceptence 
def display_summary(report: list) -> None:
  width = 48
  biggest_str = (
      f"{report[11]} ({int(report[11])})" if int(report[11]) > 0 else "None"
  )

  print("=" * width)
  print(f"{'EXPENSE SUMMARY (' + report[4] + ')':^{width}}")
  print("=" * width)

  print(f"{'Available Balance':<22}: {report[1]}")
  print(f"{'Monthly Limit':<22}: {report[3]}")
  print(f"{'Monthly Spent':<22}: {report[2]} ({report[5]:.1f}%)")
  print(f"{'Remaining Budget':<22}: {report[6]}")
  print("-" * width)

  print(f"{'Filtered Total Spent':<22}: {report[0]}")
  print(f"{'Average Expense':<22}: {report[12]:.2f}")
  print(f"{'Biggest Expense':<22}: {biggest_str}")
  print(
      f"{'Total Income':<22}: {abs(report[7][1])} ({report[7][0]} transactions)"
  )
  print("-" * width)

  print(f"{'Category':<15} | {'Count':^7} | {'Amount':>10} | {'Share':>7}")
  print("-" * width)
  categories = [
      ("Wants", report[8]),
      ("Needs", report[9]),
      ("Investments", report[10]),
  ]
  for name, data in categories:
    print(f"{name:<15} | {data[0]:^7} | {data[1]:>10} | {data[2]:>6.1f}%")
  print("=" * width)
###########################################################################################################""# Remove the zero expense acceptence 
def _add_(arg:argparse.Namespace) -> None :
    d=arg.description
    d=" ".join(d) if d else None
    if arg.income !=(arg.category=="income"):c="income"
    else:c=arg.category
    n=arg.amount
    b= c=="income"
    if (n>0)==b :n=-n
    e=tools.ex_add(d,c,n)
    display(arg.details,"block",e)

def _update_(arg:argparse.Namespace) -> None :
    if not any((arg.amount, arg.category, arg.description, arg.income)):
        raise tools.AppError(301, "Nothing to update: provide at least one field to modify.")
    d=arg.description
    d= d if d else []
    d=" ".join(d)
    ID=arg.id
    if arg.income !=(arg.category=="income"):c="income"
    elif not arg.category :  c=tools.call(ID)._category
    else:c=arg.category  
    n=arg.amount
    n= int(tools.call(ID)) if (arg.income or arg.category )and not n else n 
    b= (c=="income")
    if type(n)==int:
        if (n>0)==b :n=-n
    tools.ex_upd(ID,d,c,n)

def _delete_(arg:argparse.Namespace) -> None :
    IDs= set(ID.strip().strip("#").strip() for ID in arg.id)
    if len(IDs)>1:
        items = "\n".join(f"  - {tools.call(ID)._description}" for ID in IDs)
        answer = input(f"Confirm deletion of {len(IDs)} items:\n{items}\n[y/N]: ")
        if not answer :return
        if answer[0].strip().lower()!="y": return 
    for ID in IDs:
        display(arg.details,"tree",tools.ex_del(ID))     

def _list_(arg:argparse.Namespace) -> None :
    result=None
    b= [arg.period,arg.date]
    if any(b):
        if arg.period:
            if arg.period=="week":
                t= datetime.timedelta(7)
            if arg.period=="month":
                t= datetime.timedelta(31)
            if arg.period=="year":
                t= datetime.timedelta(365)
        else:
            t=datetime.date.today()-arg.date
        result = tools.per_ex(t)
    result=tools.ex_list(result,arg.category,arg.sort,arg.order)
    print(f"\n{'MATCHING RECORDS':^48}")
    display(arg.details,"table",result.values())

def _clear_(arg:argparse.Namespace) -> None :
    if arg.force:
        count = len (tools.all_expenses)
        answer = input(f"WARNING: This will permanently erase all {count} records and reset your balance.\n"+"Type 'CLEAR' to confirm: ")
        if answer != "CLEAR":return
    tools.clear()

def _budget_(arg:argparse.Namespace) -> None :
    if arg.limit == 0 :print("Zero budget limit not accepted . ")
    if arg.limit : 
        if arg.limit <0 :
            print("negative budget limit not accepted . ")
            arg.limit = None 
    info = tools.budget_l(arg.limit)
    new_line = f"New Limit      : {arg.limit}\n" if arg.limit else ""
    print(
        "-" * 30 + "\n"
        f"{'Previous Limit ' if arg.limit else 'Budget Limit   '}: {info[1]}\n"
        f"{'Previous Spend ' if arg.limit else 'Current Spend  '}: {info[0]}\n"
        f"{'Previous Left  ' if arg.limit else 'Remaining      '}: {info[2]}\n"
        f"{new_line}"
        + "-" * 30
        )

def _export_(arg:argparse.Namespace) -> None :
    dir= arg.dir
    dir= dir if arg.dir else " "
    dir= " ".join(dir) if len(dir)>1 else dir[0] 
    result=None
    b= [arg.period,arg.date]
    if any(b):
        if arg.period:
            if arg.period=="week":
                t= datetime.timedelta(7)
            if arg.period=="month":
                t= datetime.timedelta(31)
            if arg.period=="year":
                t= datetime.timedelta(365)
        else:
            t=datetime.date.today()-arg.date
        result = tools.per_ex(t)
    result=tools.ex_list(result,arg.category,arg.sort,arg.order)
    tools.export(dir,result)

def _summary_(arg:argparse.Namespace) -> None :
    result=None
    b= [arg.period,arg.date]
    if any(b):
        if arg.period:
            if arg.period=="week":
                t= datetime.timedelta(7)
            if arg.period=="month":
                t= datetime.timedelta(31)
            if arg.period=="year":
                t= datetime.timedelta(365)
        else:
            t=datetime.date.today()-arg.date
        result = tools.per_ex(t)
    result=tools.ex_list(result,arg.category,arg.sort,arg.order)
    rreport=tools.summary(result,0)
    display_summary(rreport)
    print(f"\n{'MATCHING RECORDS':^48}")
    display(arg.details,"table",result.values())


def build_parser() -> argparse.ArgumentParser:
  HELP_PERIOD = "Filter records by lookback period (week, month, or year)"
  HELP_DATE = "Filter records starting from a specific date (YYYY-MM-DD)"
  HELP_SORT = "Sort matching records by 'amount' or 'date' (default: date)"
  HELP_REVERSE = "Reverse the sort order (descending)"
  HELP_CATEGORY = (
      "Filter by category (wants, needs, investments, or income)"
  )
  HELP_DETAILS = (
      "Increase display detail level (-d for extended, -dd for full metadata)"
  )



  epilog_text = (
    "Examples:\n"
      "  python -m expense_tracker add -n 1500 --category needs --description"
      " Grocery shopping\n"
      "  python -m expense_tracker add -n 45000 --category income -i"
      " --description Monthly salary\n"
      "  python -m expense_tracker list --period month --sort amount -r -d\n"
      "  python -m expense_tracker summary --category wants\n"
      "  python -m expense_tracker export -d ./reports --period year"
  )

  parser = argparse.ArgumentParser(
      prog="MET",
      formatter_class=argparse.RawDescriptionHelpFormatter,
      description=(
          f"\n{pyfiglet.figlet_format('Expenses tracker')}\n"
          "Control your expenses the best way possible"
      ),
      epilog=epilog_text,
  )

  sub = parser.add_subparsers(
      dest="command",
      required=True,
      title="Command list",
  )

  # 1. ADD
  aadd = sub.add_parser(
      "add",
      aliases=["a"],
      help="Add a new expense or income record",
      description=(
          "Record a new expense or income transaction with amount, category,"
          " and description."
      ),
  )
  aadd.set_defaults(func=_add_)
  aadd.add_argument(
      "--amount",
      "-n",
      type=int,
      required=True,
      help="Transaction amount (positive integer in DA)",
  )
  aadd.add_argument(
      "--category",
      choices=["wants", "needs", "investments", "income"],
      required=True,
      help="Transaction category",
  )
  aadd.add_argument(
      "--description",
      nargs="+",
      required=True,
      help="Short description of the transaction (supports multiple words)",
  )
  aadd.add_argument(
      "--income",
      "-i",
      action="store_true",
      help="Mark this entry as income instead of an expense",
  )
  aadd.add_argument(
      "--details", "-d", action="count", default=0, help=HELP_DETAILS
  )

  # 2. UPDATE
  uupdate = sub.add_parser(
      "update",
      aliases=["u"],
      help="Update an existing transaction by ID",
      description=(
          "Modify one or more fields of an existing record using its ID."
      ),
  )
  uupdate.set_defaults(func=_update_)
  uupdate.add_argument(
      "--id", required=True, help="Target transaction ID to update"
  )
  uupdate.add_argument(
      "--amount",
      "-n",
      type=int,
      help="New transaction amount (positive integer in DA)",
  )
  uupdate.add_argument(
      "--category",
      choices=["wants", "needs", "investments", "income"],
      help="New transaction category",
  )
  uupdate.add_argument(
      "--description",
      nargs="+",
      help="New description (supports multiple words)",
  )
  uupdate.add_argument(
      "--income",
      "-i",
      action="store_true",
      help="Mark or keep the updated amount as income",
  )
  uupdate.add_argument(
      "--details", "-d", action="count", default=0, help=HELP_DETAILS
  )

  # 3. DELETE
  ddelete = sub.add_parser(
      "delete",
      aliases=["d"],
      help="Delete one or more transactions by ID",
      description=(
          "Permanently remove one or multiple records using their IDs."
      ),
  )
  ddelete.set_defaults(func=_delete_)
  ddelete.add_argument(
      "--id",
      required=True,
      nargs="+",
      help="One or more transaction IDs to delete",
  )
  ddelete.add_argument(
      "--details", "-d", action="count", default=0, help=HELP_DETAILS
  )

  # 4. LIST
  llist = sub.add_parser(
      "list",
      aliases=["l"],
      help="List and filter recorded transactions",
      description=(
          "Display matching transactions filtered by timeframe or category."
      ),
  )
  llist.set_defaults(func=_list_)
  timing = llist.add_mutually_exclusive_group()
  timing.add_argument(
      "--period", choices=["week", "month", "year"], help=HELP_PERIOD
  )
  timing.add_argument(
      "--date", type=datetime.date.fromisoformat, help=HELP_DATE
  )
  llist.add_argument(
      "--sort", choices=["amount", "date"], default="date", help=HELP_SORT
  )
  llist.add_argument(
      "--reverse", "-r", dest="order", action="store_true", help=HELP_REVERSE
  )
  llist.add_argument(
      "--category",
      choices=["wants", "needs", "investments", "income"],
      help=HELP_CATEGORY,
  )
  llist.add_argument(
      "--details", "-d", action="count", default=0, help=HELP_DETAILS
  )

  # 5. CLEAR
  cclear = sub.add_parser(
      "clear",
      aliases=["c"],
      help="Clear all recorded transactions",
      description=(
          "Delete all stored transactions and reset spending totals."
      ),
  )
  cclear.set_defaults(func=_clear_)
  cclear.add_argument(
      "--force",
      "-f",
      action="store_false",
      help="Skip the confirmation prompt and clear immediately",
  )

  # 6. BUDGET
  bbudget = sub.add_parser(
      "budget",
      aliases=["b"],
      help="View or update the monthly spending limit",
      description=(
          "Display current monthly budget status or set a new spending cap."
      ),
  )
  bbudget.set_defaults(func=_budget_)
  bbudget.add_argument(
      "--limit",
      type=int,
      help="New monthly spending limit in DA (omit to view current status)",
  )

  # 7. EXPORT
  eexport = sub.add_parser(
      "export",
      aliases=["e"],
      help="Export filtered transactions to a CSV file",
      description=(
          "Export matching records to a CSV file in the target directory."
      ),
  )
  eexport.set_defaults(func=_export_)
  eexport.add_argument(
      "--dir",
      "-d",
      required=True,
      nargs="*",
      help="Target directory path for the exported CSV file",
  )
  timing = eexport.add_mutually_exclusive_group()
  timing.add_argument(
      "--period", choices=["week", "month", "year"], help=HELP_PERIOD
  )
  timing.add_argument(
      "--date", type=datetime.date.fromisoformat, help=HELP_DATE
  )
  eexport.add_argument(
      "--sort", choices=["amount", "date"], default="date", help=HELP_SORT
  )
  eexport.add_argument(
      "--reverse", "-r", dest="order", action="store_true", help=HELP_REVERSE
  )
  eexport.add_argument(
      "--category",
      choices=["wants", "needs", "investments", "income"],
      help=HELP_CATEGORY,
  )

  # 8. SUMMARY
  ssummary = sub.add_parser(
      "summary",
      aliases=["s"],
      help="Display financial summary and category breakdown",
      description=(
          "Show budget metrics, totals, averages, and category shares for"
          " matching records."
      ),
  )
  ssummary.set_defaults(func=_summary_)
  timing = ssummary.add_mutually_exclusive_group()
  timing.add_argument(
      "--period", choices=["week", "month", "year"], help=HELP_PERIOD
  )
  timing.add_argument(
      "--date", type=datetime.date.fromisoformat, help=HELP_DATE
  )
  ssummary.add_argument(
      "--sort", choices=["amount", "date"], default="date", help=HELP_SORT
  )
  ssummary.add_argument(
      "--reverse", "-r", dest="order", action="store_true", help=HELP_REVERSE
  )
  ssummary.add_argument(
      "--category",
      choices=["wants", "needs", "investments", "income"],
      help=HELP_CATEGORY,
  )
  ssummary.add_argument(
      "--details", "-d", action="count", default=0, help=HELP_DETAILS
  )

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

    args,unknown  = build_parser().parse_known_args()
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
    ###Don't forget to raise the unknown argument eror before runing your function  
    try:
        if unknown : raise tools.AppError(300,unknown)
        args.func(args)
        tools.csv_save()
        print(tools.warnings())
    except tools.AppError as err:
        print(err)
        return 1
    return 0

