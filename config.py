import os
from dotenv import load_dotenv

load_dotenv()

PDF_PASSWORD = os.getenv("PDF_PASSWORD")
KEYWORD = os.getenv("KEYWORD")
NAME = os.getenv("NAME")
HOME_ADDRESS = os.getenv("HOME_ADDRESS")
DROPOFF_NAME = os.getenv("DROPOFF_NAME")
DROPOFF_ADDRESS = os.getenv("DROPOFF_ADDRESS")
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")
