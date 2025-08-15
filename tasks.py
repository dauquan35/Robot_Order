from robocorp.tasks import task
from robocorp import browser
from RPA.HTTP import HTTP
from RPA.Excel.Files import Files
from RPA.Tables import Tables
from RPA.PDF import PDF
from RPA.FileSystem import FileSystem
from RPA.Archive import Archive
import glob

@task
def order_robots_from_RobotSpareBin():
    """
    Orders robots from RobotSpareBin Industries Inc.
    Saves the order HTML receipt as a PDF file.
    Saves the screenshot of the ordered robot.
    Embeds the screenshot of the robot to the PDF receipt.
    Creates ZIP archive of the receipts and the images.
    """

    open_robot_order_website()
    download_csv_file()
    fill_form_with_csv_data()
    archive_receipts()

def open_robot_order_website():
    page = browser.page()
    browser.goto("https://robotsparebinindustries.com/#/robot-order")
    page.click("button:text('OK')")


def download_csv_file():
    """Downloads csv file from the given URL"""
    http = HTTP()
    http.download(url="https://robotsparebinindustries.com/orders.csv", overwrite=True)
    
def get_order(part_model):
    if part_model == 1:
        return "Roll-a-thor head"
    if part_model == 2:
        return "Peanut crusher head"
    if part_model == 3:
        return "D.A.V.E head"
    if part_model == 4:
        return "Andy Roid head"
    if part_model == 5:
        return "Spanner mate head"
    if part_model == 6:
        return "Drillbit 2000 head"
    

def fill_form_with_csv_data():
    """Read data from csv and fill in the order form"""
    tables = Tables()
    orders = tables.read_table_from_csv("orders.csv", header=True)

    for row in orders:
        fill_the_form(row)
        
        


def submit_order_with_retries(max_attempts: int = 6, wait_ms: int = 2500) -> bool:
    """Click ORDER and wait until we either see a receipt (#receipt) or an error
    banner (.alert.alert-danger). Retry ORDER on error up to max_attempts."""
    page = browser.page()
    for attempt in range(1, max_attempts + 1):
        page.get_by_role("button", name="ORDER").click()

        # Wait for success (receipt) a short while
        try:
            page.wait_for_selector("#receipt", state="visible", timeout=wait_ms)
            return True  # success
        except Exception:
            # If no receipt yet, check if the error banner showed up
            if page.locator(".alert.alert-danger").is_visible():
                # Retry the ORDER click
                continue
            # Neither receipt nor error showed in the window -> tiny pause and retry
            page.wait_for_timeout(300)

    return False  # gave up


def fill_the_form(robot_order):
    """Fill fields, submit (with retries), save the receipt, and reset the form."""
    page = browser.page()

    # Ensure form is visible before interacting
    page.wait_for_selector("#head", state="visible")

    # Select <option value="..."> directly (CSV has numeric values)
    page.select_option("#head", value=str(robot_order["Head"]))
    page.check(f"#id-body-{robot_order['Body']}")
    page.get_by_label("3. Legs:").fill(str(robot_order["Legs"]))
    page.fill("#address", str(robot_order["Address"]))

    # Submit until we get a receipt
    if not submit_order_with_retries():
        raise RuntimeError("Could not submit order after several attempts.")

    # ---- success: we have a receipt on screen ----
    screenshot_robot(robot_order)
    store_receipt_as_pdf(robot_order)
    

    # Go back to the form for the next iteration (use robust role-based selectors)
    page.get_by_role("button", name="Order another robot").click()
    page.get_by_role("button", name="OK").click()

    # Wait until the form is ready again before returning
    page.wait_for_selector("#head", state="visible")

    

'''def get_the_model():
    """Click 'Preview' button"""
    page = browser.page()
    page.click("button:text('Preview')")
'''

def screenshot_robot(robot_order):
    page = browser.page()
    pdf = PDF()
    order_number = str(robot_order['Order number'])
    #page.screenshot("robot-preview-image" ,f"output/order_{order_number}.png")
    #robot_pic = page.locator("#robot-preview-image").screenshot(path=f"output/order_{order_number}.png")
    page.locator("#robot-preview-image").screenshot(path=f"output/order_{order_number}.png")

    #pdf.add_files_to_pdf(f"output/order_{order_number}.png", f"output/receipt_{order_number}.pdf", append=True)


'''def screenshot_robot(robot_order):
    page = browser.page()
    pdf = PDF()
    order_number = str(robot_order['Order number'])

    # Take screenshot of the robot only
    robot_image_path = f"output/order_{order_number}.png"
    page.locator("#robot-preview-image").screenshot(path=robot_image_path)

    # Add robot image to the PDF receipt we already created
    receipt_pdf_path = f"output/receipt_{order_number}.pdf"
    pdf.add_files_to_pdf(
        files=[robot_image_path],
        target_document=receipt_pdf_path,
        append=True
    )
    '''


def store_receipt_as_pdf(robot_order):
    page = browser.page()
    pdf = PDF()
    order_number = str(robot_order['Order number'])
    #text = page.locator("#receipt").inner_text()
    receipt_html = page.locator("#receipt").inner_html()
    pdf.html_to_pdf(receipt_html, f"output/receipt_{order_number}.pdf")
    pdf.add_files_to_pdf([f"output/order_{order_number}.png"], f"output/receipt_{order_number}.pdf", append=True)


'''def archive_receipts():
    """Create a ZIP archive of the receipts and robot images."""
    fs = FileSystem()
    fs.create_zip_archive(
        source_dir="output",
        target_file="output/robot_orders.zip",
        include_files=["receipt_*.pdf", "order_*.png"]
    )
    #fs.remove_directory("output")  # Clean up after archiving
    #fs.remove_file("orders.csv")  # Clean up the downloaded CSV file
'''

'''def archive_receipts():
    """Create a ZIP archive of the receipts and robot images."""
    archive = Archive()
    archive.archive_folder_with_zip(
        folder="output",
        archive_name="output/robot_orders.zip",
        include=["receipt_*.pdf", "order_*.png"]  # patterns are relative to folder
    )
'''

def archive_receipts():
    """Create a ZIP archive of the receipts and robot images."""
    archive = Archive()
    archive.archive_folder_with_zip(
        './output',
        'robot_orders.zip',
        include= 'receipt_*.pdf' # patterns are relative to folder
    )

'''from RPA.Archive import Archive

lib = Archive()
lib.archive_folder_with_zip('./documents', 'mydocs.zip')
lib.archive_folder_with_zip('./tasks', 'robottasks.zip', include='*.robot')
lib.archive_folder_with_zip('./tasks', 'no_dotfiles.zip', exclude='/.*')
lib.archive_folder_with_zip('./documents', 'documents.zip', recursive=True)
lib.archive_folder_with_zip('./', 'packagelzma.zip', compression='lzma')
lib.archive_folder_with_zip('./', 'bzipped.zip', compression='bzip2')
'''

'''def archive_receipts():
    archive = Archive()
    files = glob.glob("output/receipt_*.pdf") + glob.glob("output/order_*.png")
    #archive.archive_folder_with_zip(files, "output/robot_orders.zip")
    archive.add_to_archive(files, "output/robot_orders.zip")
    '''








'''from robocorp.tasks import task
from robocorp import browser
from RPA.HTTP import HTTP
from RPA.Excel.Files import Files
from RPA.PDF import PDF

@task
def robot_spare_bin_python():
    """Insert the sales data for the week and export it as a PDF"""
    browser.configure(
        slowmo=100,
    )
    open_the_intranet_website()
    log_in()
    download_excel_file()
    fill_form_with_excel_data()
    collect_results()
    export_as_pdf()
    log_out()

def open_the_intranet_website():
    """Navigates to the given URL"""
    browser.goto("https://robotsparebinindustries.com/")

def log_in():
    """Fills in the login form and clicks the 'Log in' button"""
    page = browser.page()
    page.fill("#username", "maria")
    page.fill("#password", "thoushallnotpass")
    page.click("button:text('Log in')")

def fill_and_submit_sales_form(sales_rep):
    """Fills in the sales data and click the 'Submit' button"""
    page = browser.page()

    page.fill("#firstname", sales_rep["First Name"])
    page.fill("#lastname", sales_rep["Last Name"])
    page.select_option("#salestarget", str(sales_rep["Sales Target"]))
    page.fill("#salesresult", str(sales_rep["Sales"]))
    page.click("text=Submit")

def download_excel_file():
    """Downloads excel file from the given URL"""
    http = HTTP()
    http.download(url="https://robotsparebinindustries.com/SalesData.xlsx", overwrite=True)

def fill_form_with_excel_data():
    """Read data from excel and fill in the sales form"""
    excel = Files()
    excel.open_workbook("SalesData.xlsx")
    worksheet = excel.read_worksheet_as_table("data", header=True)
    excel.close_workbook()

    for row in worksheet:
        fill_and_submit_sales_form(row)

def collect_results():
    """Take a screenshot of the page"""
    page = browser.page()
    page.screenshot(path="output/sales_summary.png")

def export_as_pdf():
    """Export the data to a pdf file"""
    page = browser.page()
    sales_results_html = page.locator("#sales-results").inner_html()

    pdf = PDF()
    pdf.html_to_pdf(sales_results_html, "output/sales_results.pdf")

def log_out():
    """Presses the 'Log out' button"""
    page = browser.page()
    page.click("text=Log out")
    '''