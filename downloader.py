import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

load_dotenv()
URL = os.getenv("TARGET_URL")
USERNAME = os.getenv("USERNAME")
PASSWORD = os.getenv("PASSWORD")

base_dir = os.path.dirname(os.path.abspath(__file__))  
download_dir = os.path.join(base_dir, "pdf_downloads")

os.makedirs(download_dir, exist_ok=True)

options = Options()

options.set_preference("signon.rememberSignons", False)  
options.set_preference("signon.autofillForms", False)    
options.set_preference("signon.autologin.proxy", False)  
options.set_preference("security.insecure_field_warning.contextual.enabled", False)

# Deal with downloads
options.set_preference("pdfjs.disabled", True) 
options.set_preference("browser.helperApps.neverAsk.saveToDisk", "application/pdf")
options.set_preference("browser.download.useDownloadDir", True)
options.set_preference("browser.download.folderList", 2)
options.set_preference("browser.download.dir", download_dir)
options.set_preference("browser.download.manager.showWhenStarting", False)
options.set_preference("browser.download.always_ask_before_handling_new_types", False)
options.set_preference("browser.download.panel.shown", False)

driver = webdriver.Firefox(options=options)
driver.implicitly_wait(5)
driver.get(URL)
driver.maximize_window()

wait = WebDriverWait(driver, 10)

def get_next_workday():
    today = datetime.today()
    weekday = today.weekday() 

    if weekday == 4:  
        delta = 3
    elif weekday == 5:  
        delta = 2
    elif weekday == 6:  
        delta = 1
    else:
        delta = 1 

    next_workday = today + timedelta(days=delta)
    return next_workday.strftime("%m/%d/%Y")

# Login
username = wait.until(EC.visibility_of_element_located((By.NAME, "Username")))
username.clear()
username.send_keys(USERNAME)

password = wait.until(EC.visibility_of_element_located((By.NAME, "password")))
password.clear()
password.send_keys(PASSWORD)

driver.find_element(By.XPATH, "//input[@type='submit']").click()

# Navigate to pdfs
driver.switch_to.frame("AdminMenu")
driver.find_element(By.LINK_TEXT, "My Orders").click()

driver.switch_to.default_content()
wait.until(EC.frame_to_be_available_and_switch_to_it("AdminContent"))

calender = driver.find_element(By.ID, "defaultDatePicker")
calender.clear()
calender.send_keys(get_next_workday())
driver.find_element(By.NAME, "go").click() 

# Download pdfs
pdfs = driver.find_elements(By.XPATH, "//input[@value='print order']")
print(len(pdfs))
#pdfs[0].click()
# driver.find_element(By.XPATH, "(//td /input[@type='button'])[1]").click()

for index, pdf_button in enumerate(pdfs):
    try:
        driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", pdf_button)

        WebDriverWait(driver, 10).until(EC.element_to_be_clickable(pdf_button))

        pdf_button.click()
        print(f"Clicked PDF button {index + 1}")

    except Exception as e:
        print(f"Error clicking button {index + 1}: {e}")