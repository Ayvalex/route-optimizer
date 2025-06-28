import os
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.firefox.options import Options

load_dotenv()
URL = os.getenv("TARGET_URL")
USERNAME = os.getenv("USERNAME")
PASSWORD = os.getenv("PASSWORD")

options = Options()
options.set_preference("signon.autofillForms", False)
options.set_preference("signon.rememberSignons", False)
options.set_preference("credentials_enable_service", False)

driver = webdriver.Firefox(options=options)
driver.implicitly_wait(5)
driver.get(URL)
driver.maximize_window()

# Login
username = driver.find_element(By.NAME, "Username")
username.clear()
username.send_keys(USERNAME)

password = driver.find_element(By.NAME, "password")
password.clear()
password.send_keys(PASSWORD)

driver.find_element(By.XPATH, "//input[@type='submit']").click()


