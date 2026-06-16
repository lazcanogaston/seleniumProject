import time
from selenium import webdriver
from config.variables import Variable
from config.locators import Locator
from selenium.webdriver.chrome.service import Service as ChromeService
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
import winsound
duration = 1000  # milliseconds
freq = 440  # Hz



def init_driver():
    driver = webdriver.Chrome(service=ChromeService(ChromeDriverManager().install()))
    driver.maximize_window()
    wait = WebDriverWait(driver, 5)
    return driver, wait

def click(locator):
    #wait.until(EC.visibility_of_element_located((By.XPATH, locator)))
    waitUntilVisible(locator)
    print(f"el locator {locator}, esta visible")
    element = driver.find_element(By.XPATH, locator)
    element.click()
    print("click realizado")

def waitUntilVisible(locator):
    wait.until(EC.visibility_of_element_located((By.XPATH, locator)))  

def scrollToElement(actions, locator):
    actions.move_to_element(driver.find_element(By.XPATH, locator)).perform()

def sendKeys(locator, text):
    waitUntilVisible(locator)
    driver.find_element(By.XPATH, locator).send_keys(text)

driver, wait = init_driver()

actions = ActionChains(driver)
driver.get(Variable.url)

waitUntilVisible( Locator.loadedLabel)
click(Locator.acceptCookies)
click(Locator.provinceDropdown)
click(Locator.provinceOption)
click(Locator.tramiteDropdown)
click(Locator.tramiteOption)
scrollToElement(actions, Locator.acceptBtn)
click(Locator.acceptBtn)
#next page
click(Locator.entryBtn)
#next page
click(Locator.passportRB)
sendKeys(Locator.passportTextField, Variable.passport)
sendKeys(Locator.nameTextField, Variable.name)
click(Locator.acceptBTN)
#nextPage
try:
    waitUntilVisible(Locator.validateDataField)
    text = driver.find_element(Locator.validateDataField).text
    if "GASTON" in text:
        print("ahora solo queda solicitar la cita")
except:
    print("no se cargaron bien los datos")
click(Locator.acceptBTN)
for i in range(5):
    winsound.Beep(freq, duration)
#time.sleep(36000)
