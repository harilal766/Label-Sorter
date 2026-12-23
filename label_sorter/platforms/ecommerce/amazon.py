import re, sys
from pprint import pprint
from ..base_label import BaseLabel
import pandas as pd

class AmazonLabel(BaseLabel):
    ORDER_ID_PATTERN = r'\d{3}-\d{7}-\d{7}'
    TRACKING_ID_PATTERN = r'AWB#*\s\d{12}'
    
    PAGE_TYPES = BaseLabel.PAGE_TYPES + ["Invoice", "Invoice Overlap"]
    
    def __init__(self, page_text, page_table,page_num):
        super().__init__(page_text, page_table,page_num)
        #self.amazon_product_name_pattern = r'\|\s[A-Z\d]+\s\(\s[A-Z\d-]+\s\)(\s|\n)Shipping Charges'
        self.product_name_pattern = r'\|\s[A-Z\d]+\s\(\s[A-Z\d-]+\s\)(\s|\n)'
        self.ship_date_pattern = r'\d{2}\.\d{2}\.\d{4}'

        if self.page_table != None:
            self.page_table = self.page_table
        
        self.product_table = None
            
    def get_pagetype(self):
        type = None
        try:
            if self.page_table == None:
                type = self.PAGE_TYPES[0]
            else:
                if self.page_table[1][0].isnumeric():
                    type = self.PAGE_TYPES[1]
                    self.product_table = pd.DataFrame(
                        columns=self.page_table[0],data=self.page_table[1:],index=None
                    )
                else:
                    type = self.PAGE_TYPES[2]
            return type
        except Exception as e:
            print(e)
    
    def get_page_summary(self) -> dict:
        """Reads the items table in the invoice page  

        Raises:
            AttributeError: _description_

        Returns:
            dict: _description_
        """
        try:
            # start of amazon function in the future
            # Ensuring invoice pages
            #order_id_match = re.findall(self.ORDER_ID_PATTERN,self.page_text)
            
            if self.get_pagetype() == self.PAGE_TYPES[1]:
                self.order_id = self.extract_id("order")
                # Update product rows based on overlapped and normal invoice pages
                # the whole table in the invoice page is made as a 2d array, it should be made into a dictionary or pandas df form
                print(self.product_table)
                for index, row in self.product_table.iterrows():
                    if row["Sl.\nNo"]:
                        self.label_items.append(
                            {"name":row['Description'], "qty":row['Qty']}
                        )
                    print(self.label_items)
                return self.label_items
        except AttributeError:
            raise AttributeError("Check type of the table column")