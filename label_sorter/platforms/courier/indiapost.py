from label_sorter.platforms.base_label import BaseLabel

import re
import pandas as pd


class IndiapostLabel(BaseLabel):
    TRACKING_ID_PATTERN = r'EY\d{9}IN'
    
    def __init__(self,page,page_number):
        super().__init__(page,page_number)
    
    
class PostBridgeLabel(IndiapostLabel):
    def __init__(self,page,page_number):
        super().__init__(page,page_number)

    def get_pagetype(self):
        type = None
        if re.findall(self.TRACKING_ID_PATTERN,self.page_text):
            type = self.PAGE_TYPES[0]
            if self.page_table:
                print(self.page_table)
                
            self.product_table = self.get_product_table()
        return type
    
    def get_page_summary(self) -> dict:
        """
            header text is different on single and mixed items

        Returns:
            dict: _description_
        """
        # Shipping Label
        if self.get_pagetype() == self.PAGE_TYPES[0]:
            for index, row in self.product_table.iterrows():
                self.label_items.append({
                    "name" : row["Product name"], "qty" : row["Qty"]
                })
            return self.label_items