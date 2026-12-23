from label_sorter.platforms.base_label import BaseLabel
from label_sorter.platforms.ecommerce.amazon import AmazonLabel
from tests.test_filepaths import amazon_pdf
from tests.test_platforms.test_baselabel import TestBaseLabel
import pdfplumber, pytest
from pprint import pprint


class TestAmazon(TestBaseLabel):
    pdf = pdfplumber.open(amazon_pdf)
    pages = pdf.pages
    
    testing_index = 1 ; test_page = pages[testing_index]
    am_inst = AmazonLabel(
        page_text= test_page.extract_text(), page_table=test_page.extract_table(),
        page_num= testing_index+1
    )

    def test_get_page_type(self):
        pagetype = self.am_inst.get_pagetype() 
        print(pagetype)
        assert pagetype == self.am_inst.PAGE_TYPES[self.testing_index]


    def test_get_page_summary(self):
        summary = self.am_inst.get_page_summary()
        assert summary
