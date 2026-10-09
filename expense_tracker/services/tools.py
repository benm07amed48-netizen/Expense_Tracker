import os
import sys
from pathlib import Path
import csv

#############################
balance = [999999,0,False]
#############################
all_expenses = {}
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
        




def ider():
    pass