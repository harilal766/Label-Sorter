from abc import ABC, abstractmethod
import re
import pandas as pd
from pdfplumber import page


class BaseLabel:
    ORDER_ID_PATTERN : str | None = None
    TRACKING_ID_PATTERN : str | None = None
    PLATFORM : str = None
    PAGE_TYPES : list = ["Shipping Label",]
    
    def __init__(self, page : page, page_number: int = None):
        """
        This is where all the common characteristics of a label should start.
        
        Common characteristics
        1. order id
        2. tracking id
        3. page text
        4. page table
        5. page number

        Args:
            page_text (str): texts in a page
            page_table (_type_): Tables in a page
            page_num (int, optional): Page number. Defaults to None.
        """
        self.page = page
        self.page_text = self.page.extract_text()
        self.page_table = self.page.extract_tables()
        self.product_table = None
        self.page_number = page_number
        self.label_pagetype = self.get_pagetype()
        
        self.order_id: str | None = None
        self.tracking_id: str | None = None
        self.label_items: list = []
        
    def get_product_table(self):
        table = None
        col, row = None
        if self.page_table:
            if self.PLATFORM == "Amazon":
                col, row = self.page_table[0][0], self.page_table[0][1:]
            elif self.PLATFORM == "Indiapost":
                col, row = self.page_table[-1][0], self.page_table[-1][1:]

            if col and row: 
                table = pd.DataFrame(
                    columns = self.page_table[0], data = self.page_table[1:],
                    index=None
                )
        return table
        
    def extract_id(self,pattern_type:str):
        pattern_types = {
            "order" : self.ORDER_ID_PATTERN,
            "tracking" : self.TRACKING_ID_PATTERN
        }
        selected_pattern = pattern_types[pattern_type]
        try:
            if not selected_pattern:
                raise NotImplementedError("Setup the subclass before doing this.")
            id_match = re.findall(selected_pattern,self.page_text)
            
            if id_match:
                return id_match[-1]
            else:
                return None
        except KeyError:
            raise KeyError("The pattern type provided is not available")
        
    def get_pagetype(self):
        pass
        
    def get_page_summary(self):
        pass
        basic_page_summary = {
            "page_number" : self.page_number,
            "page_text" : self.page_text,
            "page_table" : self.page_table,
            
            "order_id" : self.order_id,
            "items" : self.label_items
        }
        

