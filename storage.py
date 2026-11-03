from data_types.hash import Hash_Data_Type
from data_types.list import List_Data_Type
from data_types.set import Set_Data_Type
from data_types.string import Time_To_Live


class Storage:
    def __init__(self):
        self.strings = Time_To_Live()
        self.hash = Hash_Data_Type()
        self.lists = List_Data_Type()
        self.sets = Set_Data_Type()
