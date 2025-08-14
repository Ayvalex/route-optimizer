import os
from dotenv import load_dotenv
from datetime import datetime, timedelta
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import random
import shutil

load_dotenv()
URL = os.getenv("TARGET_URL")
LOGIN_USERNAME = os.getenv("LOGIN_USERNAME")
LOGIN_PASSWORD = os.getenv("LOGIN_PASSWORD")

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

def clear_download_folder(folder):
    if os.path.exists(folder):
        shutil.rmtree(folder)
    os.makedirs(folder)

def human_delay(min_seconds=5.0, max_seconds=7.0):
    time.sleep(random.uniform(min_seconds, max_seconds))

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

def rename_pdfs(download_dir):
    pdfs = sorted(
        [f for f in os.listdir(download_dir) if f.lower().endswith(".pdf")],
        key=lambda f: os.path.getmtime(os.path.join(download_dir, f))
    )

    if len(pdfs) != 2:
        raise ValueError(f"Expected 2 PDFs, found {len(pdfs)}")
    
    date_str = get_next_workday().replace("/", "-") 

    os.rename(os.path.join(download_dir, pdfs[0]), os.path.join(download_dir, f"hh_{date_str}.pdf"))
    os.rename(os.path.join(download_dir, pdfs[1]), os.path.join(download_dir, f"ltc_{date_str}.pdf"))

clear_download_folder(download_dir)

# Login
username = wait.until(EC.visibility_of_element_located((By.NAME, "Username")))
username.clear()
username.send_keys(LOGIN_USERNAME)

password = wait.until(EC.visibility_of_element_located((By.NAME, "password")))
password.clear()
password.send_keys(LOGIN_PASSWORD)

driver.find_element(By.XPATH, "//input[@type='submit']").click()

human_delay()

# Navigate to pdfs
wait.until(EC.frame_to_be_available_and_switch_to_it("AdminMenu"))
driver.find_element(By.LINK_TEXT, "My Orders").click()

human_delay()

driver.switch_to.default_content()
wait.until(EC.frame_to_be_available_and_switch_to_it("AdminContent"))

calender = driver.find_element(By.ID, "defaultDatePicker")
calender.clear()
calender.send_keys(get_next_workday())
driver.find_element(By.NAME, "go").click() 

human_delay()

# Download pdfs
hh_button = wait.until(EC.element_to_be_clickable((By.XPATH, "//input[@value='Print All HH Orders']")))
hh_button.click()

wait.until(EC.invisibility_of_element_located((By.ID, "loading")))

ltc_button = wait.until(EC.visibility_of_element_located((By.XPATH, "//input[@value='Print All LTC Orders']")))
ltc_button.click()

time.sleep(10)

rename_pdfs(download_dir)



