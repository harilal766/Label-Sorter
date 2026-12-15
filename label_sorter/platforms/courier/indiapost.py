from label_sorter.platforms.base_label import BaseLabel

import re
import pandas as pd


class IndiapostLabel(BaseLabel):
    TRACKING_ID_PATTERN = r'EY\d{9}IN'
    
    def __init__(self, page_text, page_table = None, page_num = None):
        super().__init__(page_text, page_table, page_num)
    
    
class PostBridgeLabel(IndiapostLabel):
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
            prodname_header = 'Product name'; prodqty_header = 'Qty'
            for row in self.page_table:
                if len(row) >= 2 and type(row[0]) == list and row[0][0] == prodname_header:
                    product_df = pd.DataFrame(row[1:], columns=row[0])
                    for index, table_row in product_df.iterrows():
                        self.label_items.append({
                            "name" : table_row[prodname_header], "qty" : table_row[prodqty_header]
                        })
            return self.label_items