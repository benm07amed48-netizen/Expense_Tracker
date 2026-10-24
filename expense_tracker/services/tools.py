import os , sys , csv , random , datetime
from pathlib import Path
from functools import wraps

total_spend=1111111
#############################
balance = [999999,0,100000]
#############################
all_expenses = {"111111":["Amount","Description","Date","Category"]}
needs_expenses = {}
wants_expenses = {}
investing_expenses = {}
#############################
if sys.platform == "win32":
    local_base = Path(os.getenv('LOCALAPPDATA'))
elif sys.platform == "darwin":  
    local_base = Path.home() / "Library" / "Application Support"
else:
    local_base = Path(os.getenv('XDG_DATA_HOME', Path.home() / ".local" / "share"))
saving_path = local_base / "expense_tracker" / "expenses.csv"
saving_path.parent.mkdir(parents=True, exist_ok=True)
#############################
header = ["ID","Amount","Description","Date","Category"]
#############################


def budget (func:function):

    @wraps(func)
    def wrapper(*values):
        if values[-1]+total_spend <= balance[2]:
            return [func(*values[:-1])]
        return 201
    return wrapper


def ex_id_check (func:function):

    @wraps(func)
    def wrapper(*values):
        ID=values[0].lower().strip().strip("#")
        if ID in all_expenses.keys():
            return func(*values[1:])
        return 104
    return wrapper

def csv_load ():
    global all_expenses,needs_expenses,wants_expenses,investing_expenses
    with open(saving_path,"r",encoding="utf-8") as l:
        l=csv.reader(l)
        next(l)
        for i in l:
            all_expenses[i[0]]=i[1:]
            try:
                if i[-1]=="needs":
                    needs_expenses[i[0]]=i[1:]
                elif i[-1]=="wants":
                    wants_expenses[i[0]]=i[1:]
                elif i[-1]=="investing":
                    investing_expenses[i[0]]=i[1:]
            except IndexError:
                if i[0]=="999999":
                    balance[1:]=i[1:]
    
def csv_save (crdt:int,*ddata:list):
    with open(saving_path,"w",newline="",encoding="utf-8") as l :
        global balance
        balance[1]=crdt
        l=csv.writer(l)
        l.writerow (header)
        l.writerows(ddata)
        l.writerow (balance)
        
@budget
def ex_add ():
    pass

@ex_id_check
def ex_del ():
    pass

@ex_id_check
def ex_upd ():
    pass

@ex_id_check
def ex_get ():
    pass

def per_ex ():
    pass

@budget    
def sumarry():
    pass

def export ():
    pass

@budget
def ex_all ():
    pass

 

def ider():
    i=random.randint(2,8)
    ID= random.choice("krhituynodsblmvqcwajxgefpz")
    ID+= random.choice("krhituynodsblmvqcwajxgefpz")
    ID+= datetime.datetime.strftime(datetime.datetime.now(),format="%S")
    ID+= random.choice("krhituynodsblmvqcwajxgefpz")
    ID=ID[:i]+datetime.date.strftime(datetime.date.today(),"%d%m")+ID[i:]
    return ID