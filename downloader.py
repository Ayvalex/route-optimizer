import os
from dotenv import load_dotenv
from selenium import webdriver

load_dotenv()

url = os.getenv("TARGET_URL")

driver = webdriver.Firefox()
driver.get(url)
driver.maximize_window()