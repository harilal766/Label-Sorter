import pdfplumber, re, os,sys, logging, json
from pypdf import PdfReader, PdfWriter
from pprint import pprint
from label_sorter.platforms.base_label import BaseLabel
from label_sorter.platforms.ecommerce.shopify import ShopifyLabel
from label_sorter.platforms.ecommerce.amazon import AmazonLabel
from label_sorter.platforms.courier.indiapost import PostBridgeLabel

logging.getLogger('pdfminer').setLevel(logging.ERROR)


class LabelSorter:
    def __init__(self, pdf_path):
        """
        Handles the whole sorting operations based on the data provided by the 
        Label Platform classes.
        
        Class variables include:

        * Input filepath and output folder path.
        * Ecommerce / delivery platform of the labels.
        * Filename assigned for the miscellaneous orders.
        * Regex patterns required to remove unwanted product codes and other characters from the output pdf file.

        Args:
            pdf_path (str): filepath of the pdf file that contains the labels
        """
        self.input_filepath = pdf_path
        self.output_folder = self.input_filepath.replace(".pdf","")
        self.platform = self.find_platform()
        self.misc_filename = "Mixed"
        
        self.order_count = 0

        self.sanitization_patterns = {
            "reserved_characters_pattern" : r"[,\/\\\:\*\?\"\<\>]",
            "product_codes_pattern" : r"B0.*|HSN.*|\s\w{1,2}\d*-.*",
            "remaining_words_pattern" : r"\s{2}|\n|Shipping Charges|\/|:",
            "spaces" : r"\s{1,10}"
        }
        
    def convert_to_ocr(self):
        """Converts the scanned image pages to ocr friendly.
        Raises:
            FileNotFoundError: _description_
        """
        try:
            pass
        except FileNotFoundError:
            raise FileNotFoundError("File Not available")
        
        
    def find_platform(self) -> str:
        """Finding the platform based on the characteristics of the input file.
        
        Raises:
            Raises if no such file exists.

        Returns:
            str: Capitalized platform name if found, else None.
        """
        platform = None
        if os.path.exists(self.input_filepath) == False:
            raise FileNotFoundError("Input file does not exist....")
        try:
            platform_data = {
                "Amazon" : {
                    "id_pattern" : AmazonLabel.ORDER_ID_PATTERN,
                    "id_count" : 0
                },
                "Shopify" : {
                    "id_pattern" : ShopifyLabel.ORDER_ID_PATTERN,
                    "id_count" : 0
                },
                "Indiapost" : {
                    "id_pattern" : PostBridgeLabel.TRACKING_ID_PATTERN,
                    "id_count" : 0
                }
            }
            with pdfplumber.open(self.input_filepath) as pdf_file:
                total_pages = 0; 
                for page_index, page in enumerate(pdf_file.pages):
                    total_pages += 1
                    page_text = page.extract_text(); page_tables = page.extract_tables()
                    for platform,datas in platform_data.items():
                        order_id_match = re.findall(
                            datas["id_pattern"],page_text
                        )
                        tracking_id_match = re.findall(
                            datas.get("id_pattern",None), page_text
                        )
                        if order_id_match:
                            datas["id_count"] += 1
                        elif tracking_id_match:
                            datas["id_count"] +=1
                            
            if total_pages == platform_data["Shopify"]["id_count"]:
                platform = "Shopify"
                # this condition is not complete, need more stricter verification
            elif platform_data["Amazon"]["id_count"] > 0:
                platform = "Amazon"
            elif platform_data["Indiapost"]["id_count"] > 0:
                platform = "Indiapost"
            
        except FileNotFoundError:
            print(f"The file {self.input_filepath} does not exist.")
        else:
            return platform

    def sanitize_filename(self,input_filename:str):
        """Removes Reserved characters and product codes from the filename to 
        make it suitable for file naming.

        Args:
            filename (str): filename from the pdf page.

        Raises:
            TypeError: If the filename is not a string.

        Returns:
            str : filename with unwanted characters removed.
        """
        try:
            for name, pattern in self.sanitization_patterns.items():
                input_filename = re.sub(pattern," ",input_filename)
            return input_filename
        except TypeError as te:
            raise TypeError(f"Got {type(input_filename)} instead of string in sanitized filename")
            
    def populate_summary_dictionary(self, ):
        """
            Since both single item and mixed items orders needs a detailed summary of each item in it.
            its better to make a seperate function that will take care of this,
            it should take the summary dictionary as the parameter.
        """
        try:
            pass
        except KeyError:
            print("Key error detected.")


    def create_sorting_summary(self):
        """Adds the product names, variations, the page numbers which consists
        of it in nested dictionary format. 
        
        Raises:
            AttributeError: _description_

        Returns:
            dict : dictionary that contains full summary of the input pdf file.
        """
        # summary dictionaries
        summary_dict = {}; single_items_summary = {}; mixed_items_summary = {}
        try:
            with pdfplumber.open(self.input_filepath) as pdf_file:
                self.order_count = 0
                for page_index, page in enumerate(pdf_file.pages):
                    page_text = page.extract_text(); page_table = page.extract_table()
                    page_number = page_index+1
                    pages = [page_number-1, page_number] if self.platform == "Amazon" else [page_number]
                    page_data = {
                        "Shopify" : ShopifyLabel(page_text=page_text, page_table=page_table,page_num=page_number),
                        "Amazon" : AmazonLabel(page_text=page_text, page_table=page_table,page_number=page_number),
                        "Indiapost" : PostBridgeLabel(page_text=page_text, page_table=page_table, page_num=page_number)
                    }
                
                    if self.platform == "Shopify":
                        label_instance = ShopifyLabel(page_text=page_text, page_table=page_table,page_num=page_number)
                    elif self.platform == "Amazon":
                        label_instance = AmazonLabel(page = page,page_text=page_text, page_table=page_table,page_number=page_number)
                        #label_instance = AmazonLabel(page = page,page_text=page_text, page_table=page_table,page_num=page_number)
                    elif self.platform == "Indiapost":
                        label_instance = PostBridgeLabel(page_text=page_text, page_table=page_table, page_num=page_number)

                    #print(f"Platform : {self.platform}")
                    #print("Page summary")


                    if label_instance != None:
                        page_summary = label_instance.get_page_summary()
                        

                        if page_summary != None and len(page_summary.keys) > 0:
                            pages_to_insert = [label_instance.page_number - 1,label_instance.page_number] if self.platform == "Amazon" else [label_instance.page_number]
                            variation_names = summary_dict.keys()
                            if len(page_summary) == 1:
                                page_summary = page_summary[0]
                                prodname = self.sanitize_filename(page_summary["name"])
                                prodqty = page_summary["qty"]
                                
                                if not prodname in variation_names:
                                    summary_dict[prodname] = {}
                                    
                                if not prodqty in summary_dict[prodname].keys():
                                    summary_dict[prodname][prodqty] = []
                                
                                summary_dict[prodname][prodqty] += pages_to_insert
                            
                            elif len(page_summary) > 1:
                                if not self.misc_filename in variation_names:
                                    summary_dict[self.misc_filename] = {
                                        "pages" : [], f"{self.misc_filename} summary" : {}
                                    }    
                                summary_dict[self.misc_filename]["pages"] += pages_to_insert
                        else:
                            pass
                            #print(f"Page summary is empty for page {page_number}.")

        except AttributeError as ae:
            raise AttributeError(f"Attribute issues found at summary dictionary : \n {ae}")
        else:
            #print(summary_dict)
            return summary_dict
            
    def create_pdf_file(self, pdf_name, page_numbers):
        """create each of the output pdf file based on the page numbers
        from the input file and the assigned name.

        Args:
            pdf_name (str): Name of the pdf file
            page_numbers (_type_): _description_
        """
        if page_numbers == None:
            sys.exit("Received Nonetype instead of page numbers")
        try:
            reader = PdfReader(self.input_filepath); writer = PdfWriter()
            # adding pages to the writer
            for page in page_numbers:
                writer.add_page(reader.pages[page-1])
                
            page_count = len(page_numbers)
            order_count = int(page_count/2) if self.platform == "Amazon" else page_count
            
            sorted_pdf_file = f"{re.sub(r"[\|\.\/]*",r"",pdf_name)} - {order_count} order{"s" if order_count > 1 else ""}.pdf"
        except Exception as e:
            print(e)
        else:
            if writer:
                if sorted_pdf_file:
                    out_filepath = os.path.join(self.output_folder, sorted_pdf_file)
                    with open(out_filepath, "wb") as out_pdf:
                        writer.write(out_pdf)        
            
    def create_sorted_pdf_files(self):
        """Generates out pdf files by parsing the summary dictionary.
        """
        summary_dict = self.create_sorting_summary()
        print(f"Summary : {summary_dict}")
        if len(summary_dict.keys()) == 0:
            sys.exit("Cannot sort with empty summary...")
            
        #order_count = None; page_numbers = None
        output_file = None 
        # Create output folder if not created already.
        if not os.path.exists(self.output_folder):
            os.makedirs(self.output_folder)
            print(f"Created output folder : {self.output_folder}")

        output_count = 0
        try:
            for sorting_key, value in summary_dict.items():
                # Assigning output file name and its pages according to order type
                # single item orders
                if sorting_key != self.misc_filename:
                    #print(f"Writing Single item order",end=", ")
                    for qty,page_list in value.items():
                        output_count += 1
                        self.create_pdf_file(
                            pdf_name = f"{output_count} - {sorting_key} - {qty}", page_numbers=page_list
                        )
                else:
                    output_count += 1
                    self.create_pdf_file(
                        pdf_name = f"{output_count} - {self.misc_filename}", page_numbers= value.get("pages",None)
                    )
        except Exception as e:
            print(f"Err : {e}")
            
    def check_output(self):
        """Make sure the output folder and its contents exists
        iterate output files and find the order count of each file
        add it and get the total count,
        it should match with the number of invoice pages.
        """
        output_files = sorted(os.listdir(self.output_folder))
        output_order_count = 0
        order_count_pattern = r'(\d{1,2})\s(order|orders).pdf'
        for filename in output_files:
            order_count_match = re.search(order_count_pattern,filename)
            output_order_count += int(order_count_match.group(1))
        return output_order_count == self.order_count