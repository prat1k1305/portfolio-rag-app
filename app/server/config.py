# app/server/config.py
import os
from pathlib import Path
from dotenv import load_dotenv
from app.server.config_parser import CustomConfigParser

load_dotenv()

# Load config.ini and set env variables
config_ini_path = Path(__file__).parent / "config.ini"
if config_ini_path.exists():
    config_parser = CustomConfigParser(str(config_ini_path))
    configDict = config_parser.configDict
else:
    configDict = {}


