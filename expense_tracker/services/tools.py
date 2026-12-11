import os , sys , csv , random , datetime
from pathlib import Path
from functools import wraps
from expense_tracker.models.classes import expense



#############################
class AppError(Exception):
    CODES = {
    104:"ERROR : Expense ID not found",
    122:"ERROR : No expenses found to export",
    401:"ERROR : Export path cannot be empty",
    404:"ERROR : Target directory does not exist:",
    300:"ERROR : Unrecognized extra arguments ignored:",
    301:"ERROR : Nothing to update, provide at least one field to modify",

    }


    def __init__(self ,code: int, data=None):
        self.code = code
        message = self.CODES.get(code, f"not identified error code ({code})")+f"{data if data else ""} ."
        super().__init__(message)


#############################
warning=[]
def warnings() -> str:

    """
    return all queued warning or status messages based on CODES .
    """

    CODES = {
    1:"Operation Cancelled.",
    201:"Spend limit exceeded.",
    202:"Budget limit exceeded and available balance is negative.",
    114:"No expenses found within the specified timeframe.",
    124:"No expenses found in the specified category."
    
    }
    if not warning:
        return "\nOperation succeeded ."
    else:
        return "\nWarnings: "+"".join((f"\n{CODES[problem]}") for problem in warning) 
        


#############################
balance = [0,0,0,0]
# [budget ,total spent ,spend limit ,Last reset ]

#############################
all_expenses = {}

#############################
if sys.platform == "win32":
    local_base = Path(os.getenv('LOCALAPPDATA'))
elif sys.platform == "darwin":  
    local_base = Path.home() / "Library" / "Application Support"
else:
    local_base = Path(os.getenv('XDG_DATA_HOME', Path.home() / ".local" / "share"))
saving_path = local_base / "expense_tracker" / "expenses.csv"

#############################

def new_user(*user_balance) -> list:

    """
    Initializes a new user profile and creates the initial storage file.

    Inputs:
        - Unpacked positional integers (*args of type int), NOT a list or container.
        - Must provide 3 integers in strict order:
          (current balance, initial spent amount, spending budget limit).

    Outputs:
        - None (updates global state and performs file I/O side effects only).

    Workflow:
        - Ensures the parent storage directory exists, creating it if missing.
        - Converts the unpacked arguments into a list and updates the global balance state.
        - Invokes the file save routine to create the CSV file and write the initial row.
    """

    global balance
    saving_path.parent.mkdir(parents=True, exist_ok=True)
    balance=[*user_balance,datetime.date.today()]

def budget (func):
    @wraps(func)
    def wrapper(*values):
        if values[-1]<0:
            pass
        elif values[-1] + balance[1] >= balance[2] and values[-1]>balance[0]:
            warning.append(202)
        elif values[-1] + balance[1] >= balance[2]:
            warning.append(201)
        return func(*values)
    return wrapper


def ex_id_check (func):

    @wraps(func)
    def wrapper(*values):
        ID=values[0].lower().strip().strip("#").strip()
        if ID in all_expenses.keys():
            return func(ID,*values[1:])
        raise AppError(104)
    return wrapper


def csv_load () -> dict :

    """
    Loads expense data from the CSV file into the global dictionary.
    Workflow:
    - Opens the CSV file in append/read mode ('r').
    - Reads the 'balance' and return it into numbers.
    - Passing each row to the expense class to make as objects
    """

    global all_expenses,balance
    with open(saving_path,"r",encoding="utf-8") as f:
        l = csv.reader(f)
        balance =next(l)
        for j in range(3) :
            balance[j]=int(balance[j])
        balance[3]=datetime.datetime.strptime(balance[3],"%Y-%m").date()
        for i in l:
            i[-1]=int(i[-1])
            i[2]=datetime.datetime.strptime(i[2],"%Y-%m-%d").date()
            all_expenses[i[0]]=expense(*i)
    if (balance[3].month,balance[3].year)!=(datetime.datetime.now().month,datetime.datetime.now().year):
        balance[1]=0
        balance[3]=datetime.datetime.now().date()



def csv_save () -> int :

    """
    Persists the current balance state and expense records to a CSV file.

    Inputs:
        - take all_expenses as an auto argument .
        - Each yielded sequence must contain 5 fields in strict column order:
          (ID, description, date, category, amount).

    Outputs:
        - None (performs file I/O side effects only).

    Behavior:
        - Overwrites the target CSV file.
        - Writes the balance state as the first row.
        - Iterates over each unpacked object to serialize it as a CSV row.
    """

    with open(saving_path,"w",newline="",encoding="utf-8") as f :
        l=csv.writer(f)
        record=[*balance[:-1],balance[3].strftime("%Y-%m")]
        l.writerow (record)
        l.writerows(all_expenses.values())



@budget
def ex_add (description:str, category:str, amount:int) -> expense:

    """
    Creates a new expense or income record, stores it in `all_expenses`, and updates the global `balance`.

    Inputs:
        - description (str): Short description of the transaction.
        - category (str): Classification label matching one of the allowed categories (e.g., "wants", "needs", "investments").
        - amount (int): Transaction value (positive for expenses, negative for income).

    Outputs:
        - expense: The newly created `expense` object stored under its generated ID.

    Behavior:
        - Wrapped by `@budget` to trigger budget threshold checks after recording the transaction.
        - Generates a unique string identifier via `ider()` and instantiates an `expense` object with today's date.
        - Deducts `amount` from `balance[0]` (increasing available balance when `amount` is negative) and adds positive amounts to monthly spending (`balance[1]`).
    """
    
    identifier=ider()
    creature=expense(identifier,description,div=category,num=amount)
    all_expenses[identifier]=creature
    balance[0]-=amount
    if amount>0:
        balance[1]+=amount
    return creature
    

@ex_id_check
def ex_del (ID:str) -> int : 
    
    """
    Delete an existing expense by ID and restore its amount to the current balance.

    Args:
        ID (str): Unique identifier of the expense to remove.

    Returns:
        int: Status code 0 upon completion.
    """
    
    num = int(all_expenses[ID])
    balance[0] += num
    if num > 0:
        balance[1] -= num
    return all_expenses.pop(ID)

@budget
def _core(ID_,description_,division_,value_) -> int :
    
    """
    Internal helper to update an expense amount, recalculate balances, and trigger budget checks.
    """
    
    all_expenses[ID_].update(num=value_,div=division_,dsc=description_)
    balance[0]-=value_
    if value_>0: balance[1]+=value_
    
@ex_id_check
def ex_upd (ID,de,di,n) -> int :

    """
    Update one or more fields (description, division, or amount) of an existing expense.

    Args:
        ID (str): Unique identifier of the target expense.
        de (str | None): New description, or None to keep current.
        di (str | None): New division/category, or None to keep current.
        n (int | float | None): New amount; triggers balance recalculation and budget check if provided.

    Returns:
        int: Status code 0 upon completion.
    """
    
    if n is not None:
        num=int(all_expenses[ID])
        balance[0]+=num
        if num>0: balance[1]-=num
        _core(ID,de,di,n)
    else:
        all_expenses[ID].update(dsc=de,div=di)
    return all_expenses[ID]

def per_ex (period:datetime.timedelta) -> dict :

    """
    Filters expense records from `all_expenses` that fall within a specified lookback duration from today's date.

    Inputs:
        - period (datetime.timedelta): The lookback time span subtracted from today's date (e.g., `timedelta(days=7)`).

    Outputs:
        - dict: A dictionary mapping record IDs to `expense` objects dated on or after the computed cutoff date.

    Behavior:
        - Calculates the cutoff date (`reference`) by subtracting `period` from `datetime.date.today()`.
        - Iterates through `all_expenses` and copies matching records into a new dictionary without modifying the global store.
    """
    
    reference = datetime.date.today()-period
    records={}
    for ex in all_expenses.items():
        if ex[1]._date >= reference:
            records[ex[0]]=ex[1]
    if len(records)==0:warning.append(114)
    return records


#####################################################################################THERE will be an error here because i will forgot to put the zero verification number for the budget decorator 
@budget    
def summary(expenses:dict,checks:int=0) -> list : 
    """
    Aggregates financial metrics, category breakdowns, and budget status for a given collection of expense records.

    Inputs:
        - expenses (dict, optional): Mapping of record IDs to `expense` objects to analyze. Defaults to `all_expenses`.
        - checks (int, optional): Control flag passed to the `@budget` decorator (defaults to 0).

    Outputs:
        - list: A 13-element report ordered strictly by index:
        [0]  total_spent (int | float): Sum of positive expenses in the provided dictionary.
        [1]  available_balance (int | float): Current remaining balance (`balance[0]`).
        [2]  monthly_spent (int | float): Total spending recorded in the current month (`balance[1]`).
        [3]  monthly_limit (int | float): Configured monthly spending cap (`balance[2]`).
        [4]  period_label (str): Formatted active month and year (`%b,%Y`, e.g., "Dec,2026").
        [5]  spent_percentage (float): Percentage of the monthly limit consumed.
        [6]  free_spending (int | float): Remaining allowance before reaching the monthly limit.
        [7]  income (list): `[count, total_amount]` for records with negative amounts.
        [8]  wants (list): `[count, total_amount, percentage_of_total]` for the "wants" category.
        [9]  needs (list): `[count, total_amount, percentage_of_total]` for the "needs" category.
        [10] investments (list): `[count, total_amount, percentage_of_total]` for the "investments" category.
        [11] biggest (expense): The `expense` instance with the highest positive amount (or a default zero-value instance if none exist).
        [12] average (float | int): Mean value of positive expenses in `expenses` (0 when no positive expenses exist).

    Behavior:
        - Wrapped by `@budget` to evaluate and display budget status alerts upon invocation.
        - Computes global monthly budget metrics (`free_spending`, `spent_percentage`) from the shared `balance` list.
        - Iterates once over `expenses`, separating negative entries (income) from positive entries (spending) while tracking category totals and the single largest expense.
        - Guards against division by zero when computing category percentages and average spending if no positive expenses are present.
    """
    
    free_spending=balance[2]-balance[1]
    spent_percentage=(balance[1]/balance[2])*100
    report=[0]
    wants=[0,0,0]
    needs=[0,0,0]
    investments=[0,0,0]
    income=[0,0]
    biggest=expense("00000000","Default value")
    average=0
    expenses=all_expenses if expenses is None else expenses

    for ID in expenses.keys():
            if int(expenses[ID])<0:
                income[0]+=1
                income[1]+=int(expenses[ID])
            else:
                report[0]+=int(expenses[ID])
                if int(expenses[ID]) >int(biggest):
                    biggest=expenses[ID]
                if expenses[ID]._category=="wants":
                    wants[0]+=1
                    wants[1]+=int(expenses[ID])
                elif expenses[ID]._category=="needs":
                    needs[0]+=1
                    needs[1]+=int(expenses[ID])
                elif expenses[ID]._category=="investments":
                    investments[0]+=1
                    investments[1]+=int(expenses[ID])
    if report[0]!=0:
            average=report[0]/(wants[0]+needs[0]+investments[0])
            needs[2]=(needs[1]/report[0])*100
            wants[2]=(wants[1]/report[0])*100
            investments[2]=(investments[1]/report[0])*100
    #total spent in giving list ,balance ,spent percentage ,free to spend ,each div num&spending&percentage from total ,biggest spent ,average
    report.extend([*balance[:3],balance[3].strftime("%b,%Y"),spent_percentage,free_spending,income,wants,needs,investments,biggest,average])
    return report

def export(path: str, expenses: dict) -> str:

    """
    Creates a new CSV report file containing a structured budget summary at the top followed by itemized expense records.
    
    Inputs:
      - path (str): Destination file path where the new CSV file will be created.
      - expenses (dict, optional): Mapping of record IDs to `expense` objects to export. Defaults to `all_expenses`.
    
    Outputs:
      - str: The finalized file path of the newly created CSV report.
    
    Raises:
      - ValueError: If `path` is empty or not a valid string.
      - IsADirectoryError: If `path` points to an existing folder instead of a file name.
      - FileNotFoundError: If the parent directory of `path` does not exist.
    
    Behavior:
      - Validates the target path, verifies the parent directory exists, and appends `.csv` if missing.
      - Calls `summary(expenses)` to compute balance status, spending ratios, and category totals.
      - Writes the summary section at the top using `""` for horizontal cell spacing and `[]` for blank separator rows, followed by the records table.
    """

    if not path or not isinstance(path, str) or not path.strip():
        raise AppError(401)
    path = os.path.join(path, f"Expense_report_{datetime.date.today()}.csv")
    parent_dir = os.path.dirname(os.path.abspath(path))
    if not os.path.isdir(parent_dir):
        raise AppError(404,path)

    if expenses is None :
        expenses=all_expenses
    if not expenses:
        raise AppError(122)
    report = summary(expenses,0)

    with open(path, mode="w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        # 1. Core balance values
        writer.writerow(["Available Balance", "Monthly Spent", "Monthly Limit", "Active Period"])
        writer.writerow([report[1], report[2], report[3], report[4]])
        writer.writerow([])

        # 2. Horizontally spaced budget & period metrics
        writer.writerow(["Free Spending", report[6], "", "Spent Percentage", f"{report[5]:.2f}%"])
        writer.writerow(["Period Total Spent", report[0], "", "Average Expense", round(report[12], 2)])
        writer.writerow(["Biggest Expense", report[11]._description, int(report[11])])
        writer.writerow(["Income (Count / Total)", f"{report[7][0]} / +{abs(report[7][1])}"])
        writer.writerow([])

        # 3. Category breakdown
        writer.writerow(["Category", "Count", "Total Spent", "Share (%)"])
        writer.writerow(["Wants", report[8][0], report[8][1], f"{report[8][2]:.2f}%"])
        writer.writerow(["Needs", report[9][0], report[9][1], f"{report[9][2]:.2f}%"])
        writer.writerow(["investments", report[10][0], report[10][1], f"{report[10][2]:.2f}%"])

        # Two blank rows to visually separate summary from records
        writer.writerow([])
        writer.writerow([])

        # 4. Expense records table
        writer.writerow(["ID", "Description", "Date", "Category", "Amount"])
        for record in expenses.values():
            row=list(record)
            if row[-1]<0:
                row[-1] = f"+{abs(row[-1])}"
            writer.writerow(row)

    return path


def ider() -> str:

    """
    Generates a unique 8-character expense ID formatted as DDMMXXXX.
    """

    date_prefix = datetime.datetime.now().strftime("%d%m")
    while True:
        random_suffix = "".join(random.choices("abcdefghijklmnopqrstuvwxyz0123456789", k=4))
        expense_id = f"{date_prefix}{random_suffix}"
        if expense_id not in all_expenses: return expense_id


def clear():
    
    """
    Clear all expense records, reset current spending to zero, and update the reset date.
    """

    all_expenses.clear()
    global balance
    balance[1]=0
    balance[-1]=datetime.date.today()
    

def budget_l(limit:int=None):

    """
    Retrieve a snapshot of the current budget status and optionally update the spend limit.

    Args:
        limit (int | None): New monthly spend limit to apply, or None to only view status.

    Returns:
        list: Pre-update budget summary containing [current_spent, spend_limit, remaining_balance].
    """

    report = []
    report.append(balance[1])
    report.append(balance[2])
    report.append(balance[2]-balance[1])
    if limit:
        balance[2]= limit
        if balance[1]>= limit :
            warning.append(201)
    return report

@ex_id_check
def call(ID:str):
    return all_expenses[ID]

def ex_list(exes:dict,div=None, sort=None, order=False) -> dict :
    records=[]
    if exes is None:
        exes = all_expenses
    if not exes : 
        return dict(records)

    """
    Filter and sort expense records without modifying the original storage.
    """
    
    records = list(exes.items())
    if div is not None:
        records = [item for item in records if item[1]._category == div]
        if len(records)==0:
            warning.append(124)
    if sort == "amount":
        records = sorted(records, key=lambda item: int(item[1]), reverse=order)
    elif sort == "date":
        records = sorted(records, key=lambda item: item[1]._date, reverse=order)
        
    return dict(records)