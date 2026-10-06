from datetime import date




class expense :

    def __init__(self ,di:str ,dsc:str ,num:int = 0 ,dt:date = date.today() ,div:str = "wants"):
        self.__exid = di 
        self.__amount = num
        self.__description = dsc
        self.__date = dt
        self.__category = div

    def __iter__(self):
        return f"you spent {self.__amount} for {self.__description} at {self.__date} considered as {self.__category}"
    
    def __add__(self, other):
        if not isinstance(other,self.__class__):
            raise TypeError (f"you cannot add an expense to {other.__class__}" )
        self.__class__("0000","sum",self.__amount+other.__amount)

    #--> remember to to come back here for fixing the id len 

    def listing (self):
        return [self.__description,self.__amount,self.__category,self.__date]

    def update(self ,dsc:str ,num:int ,div:str):
        if not dsc:
            self.__description=dsc
        if not num:
            self.__amount=num
        if not div:
            self.__category=div
        
    @classmethod
    def objecting (cls,*keys):
        return cls(keys)

