from label_sorter.platforms.base_label import BaseLabel

import re


class IndiapostLabel(BaseLabel):
    TRACKING_ID_PATTERN = r'EY\d{9}IN'
    
    def __init__(self, page_text, page_table = None, page_num = None):
        super().__init__(page_text, page_table, page_num)
    
    
    def get_pagetype(self):
        type = None
        if re.findall(self.TRACKING_ID_PATTERN,self.label_page_text):
            type = self.PAGE_TYPES[0]
        return type
    
    def get_page_summary(self) -> dict:
        """
            header text is different on single and mixed items

        Returns:
            dict: _description_
        """
        # Shipping Label
        if self.get_pagetype() == self.PAGE_TYPES[0]:
            self.tracking_id = self.extract_id("tracking")
            header_pattern = 'Product name'
            for row in self.page_table[0]:
                if len(row) == 3 and row[0] == None:
                    self.label_items.append({
                        "name" : row[1], "qty" : row[2]
                    })
            return self.label_items