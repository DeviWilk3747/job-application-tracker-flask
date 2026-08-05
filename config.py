import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ["SECRET_KEY"]
    SQLALCHEMY_DATABASE_URI = os.environ["DATABASE_URL"]
    SQLALCHEMY_TRACK_MODIFICATIONS = False

class TestConfig(Config):
    """Configuration for the test suite.
    
    Inherits everything from Config, then points the app at a separate
    database so tests never touch real data.
    """
    SQLALCHEMY_DATABASE_URI = os.environ["TEST_DATABASE_URL"]
    TESTING = True
