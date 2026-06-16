import pytest
from selenium import webdriver
from variables import Variable

@pytest.fixture(scope= 'class')
def init_driver():
    driver = webdriver.Chrome(Variable.chromeDriver)
    return driver