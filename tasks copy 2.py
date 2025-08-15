from robocorp.tasks import task
from robocorp import browser
from RPA.HTTP import HTTP
from RPA.Excel.Files import Files
from RPA.Tables import Tables
from RPA.PDF import PDF
from RPA.FileSystem import FileSystem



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
        #screenshot_robot(row)
        


def fill_the_form(robot_order):
    """Fills in the sales data and click the 'ORDER' button"""
    page = browser.page()

    #page.wait_for_selector("#head")

    page.select_option("#head", str(robot_order['Head']))
    page.check(f"#id-body-{robot_order['Body']}")
    #page.fill("#1754762059681", str(robot_order['Legs']))
    page.get_by_label("3. Legs:").fill(str(robot_order['Legs']))
    page.fill("#address", str(robot_order['Address']))
    page.click("button:text('ORDER')")
   
    if page.locator(".alert.alert-danger").is_visible():
        page.click("button:text('ORDER')")
        store_receipt_as_pdf(robot_order)
    else:
        store_receipt_as_pdf(robot_order)
        page.click("button:text('ORDER ANOTHER ROBOT')")
        page.click("button:text('OK')")

    

'''def get_the_model():
    """Click 'Preview' button"""
    page = browser.page()
    page.click("button:text('Preview')")
'''

'''def screenshot_robot(robot_order):
    page = browser.page()
    order_number = str(robot_order['Order number'])
    #page.screenshot("robot-preview-image" ,f"output/order_{order_number}.png")
    page.locator("#robot-preview-image").screenshot(path=f"output/order_{order_number}.png")

    sales_results_html = page.locator("#sales-results").inner_html()
    pdf.html_to_pdf(sales_results_html, "output/sales_results.pdf")
'''

def store_receipt_as_pdf(robot_order):
    page = browser.page()
    pdf = PDF()
    order_number = str(robot_order['Order number'])
    #text = page.locator("#receipt").inner_text()
    receipt_html = page.locator("#receipt").inner_html()
    pdf.html_to_pdf(receipt_html, f"output/receipt_{order_number}.pdf")
    #pdf.add_files_to_pdf(f"output/order_{order_number}.png", f"output/receipt_{order_number}.pdf", append=True)