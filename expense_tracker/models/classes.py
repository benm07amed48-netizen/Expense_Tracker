from datetime import date




class expense :

    categories=["wants","needs","investments","income"]

    def __init__(self, ID: str, dsc: str, dt: date = None, div: str = "wants", num: int = 0):
        self._expense_id = ID
        self._description = dsc
        self._date = dt if dt else date.today()
        self._category = div
        self._amount = num

    def __str__(self):
        return f"you spent '{self._amount}' for {self._description} at {self._date} considered as {self._category}"
    
    def __int__(self):
        return self._amount


    def __iter__(self):
        yield from (self._expense_id, self._description, self._date, self._category, self._amount)

    def update(self ,dsc:str=None ,div:str=None ,num:int=None):
        if dsc:
            self._description=dsc
        if num:
            self._amount=num
        if div:
            self._category=div
        

