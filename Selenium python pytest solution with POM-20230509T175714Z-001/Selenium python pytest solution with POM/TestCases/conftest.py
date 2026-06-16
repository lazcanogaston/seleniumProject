import pytest
from selenium import  webdriver
from Config.config import TestData
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import random
from filelock import FileLock
from Pages.basePage import BasePage
from Utilities.dataSetsHandler import DataSetHandler
from Utilities.masterData import MasterData
from Utilities.dynamoDB import DynamoDB
from Utilities.logger import Logger
import json

@pytest.fixture(scope="session")
def session_data_master(tmp_path_factory, worker_id):
    if worker_id == "master":
    # not executing in with multiple workers, just produce the data and let
    # pytest's fixture caching do its job
        return MasterData.get_data()
    # get the temp directory shared by all workers
    root_tmp_dir = tmp_path_factory.getbasetemp().parent
    fn = root_tmp_dir / "data.json"
    with FileLock(str(fn) + ".lock"):
        if fn.is_file():
            data = json.loads(fn.read_text())
        else:
            data = MasterData.get_data()
            fn.write_text(json.dumps(data))
    return data
@pytest.fixture(scope="session")
def run(tmp_path_factory, worker_id):
    if worker_id == "master":
        return DynamoDB.runs()
    root_tmp_dir = tmp_path_factory.getbasetemp().parent
    fn = root_tmp_dir / "number.json"
    with FileLock(str(fn) + ".lock"):
        if fn.is_file():
            number = json.loads(fn.read_text())  
        else:
            number = DynamoDB.runs()
            fn.write_text(json.dumps(str(number)))
    return number

@pytest.fixture(scope="class")
def init_driver(request):
    if TestData.executionAgent == "chromeAWS":
        chrome_options = Options()
        prefs = {'download.default_directory' : '/home/vsts/work/1/s/Resources',
        "download.prompt_for_download": False,
        "download.directory_upgrade": True}
        chrome_options.add_experimental_option('prefs', prefs)
        chrome_options.add_argument('start-maximized')
        """
        chrome_options.add_argument("--remote-debugging-port="+str(port))
        chrome_options.add_argument('--remote-debugging-address=0.0.0.0')
        chrome_options.add_argument('--headless')
        chrome_options.add_argument('--disable-gpu')
        chrome_options.add_argument('--no-sandbox')
        web_driver = webdriver.Chrome(executable_path = TestData.CHROME_EXECUTABLE_PATH, options=chrome_options) 
        """
        web_driver = webdriver.Remote(command_executor='http://selenium-hub-lb-1379629252.us-east-2.elb.amazonaws.com/wd/hub', options=chrome_options)
    elif TestData.executionAgent == "chromeLocal":
        chrome_options = webdriver.ChromeOptions()
        prefs = {'download.default_directory' : 'C:\\downloadManualSigFiles',
        "download.prompt_for_download": False,
        "download.directory_upgrade": True}
        chrome_options.add_experimental_option('prefs', prefs)
        chrome_options.add_argument("start-maximized")
        web_driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    request.cls.driver = web_driver
    yield web_driver
    web_driver.quit()
