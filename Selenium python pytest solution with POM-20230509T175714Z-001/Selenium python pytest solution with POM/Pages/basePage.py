
from selenium.webdriver.common.by import By
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support import expected_conditions
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import *
from Config.locators import Locators
from Config.variables import *
from selenium.webdriver.remote.webelement import WebElement
import time
from abc import ABC, abstractmethod
class BasePage(ABC):

    @abstractmethod
    def __init__(self, driver):
        self.driver = driver
        self.wait = WebDriverWait(self.driver, 45)
        self.actions = ActionChains(self.driver)
    # actions para scrollear, hacer click, etc
    # lo mismo se puede hacer con js
    # o directo desde los webelements o webdriver

    def findElement(self, locator):
        return self.driver.find_element(By.XPATH,locator)

    def findElements(self, locator):
        return self.driver.find_elements(By.XPATH,locator)

    def click(self, locator):
        self.waitUntilElementIsClickeable(locator)
        self.findElement(locator).click()

    def waitUntilElementIsClickeable(self, locator):
        #self.dynamicWait(locator)
        self.wait.until(expected_conditions.element_to_be_clickable((By.XPATH, locator)))
    
    def JSClick(self, locator):
        self.waitUntilElementIsClickeable(locator)
        self.driver.execute_script("arguments[0].click();", self.findElement(locator))

    def switchToTab(self, tabIndex):
        self.driver.switch_to.window(self.driver.window_handles[tabIndex])  #windows handles is an array so index starts from 0

    def switchFrame(self, frameIndex):
        iframes = self.findElements(Locators.switchFrame)
        self.driver.switch_to.frame(iframes[(frameIndex)])
    
    def getPageName(self):
        return self.driver.title

    def waitUntilNumberOfWindowsToBe(self, numOfTabs):
        self.wait.until(EC.number_of_windows_to_be(numOfTabs))
    
    def waitUntilUrlContains(self, text):
        self.wait.until(EC.url_contains(text))
    
    def waitUntilAtributeHasText(self, locator, attribute, value):
        self.wait.until(
            expected_conditions.text_to_be_present_in_element_attribute((By.XPATH, locator), attribute, value))

    def isDisplayed(self, locator):
        return self.findElement(locator).is_displayed()

    def actionsSendKeys(self, key):
            self.actions.send_keys(key)
            self.actions.perform()

        # Completar campos de texto por parametro
    def populateTextField(self, locator, textValue):
        self.scrollToElement(locator)
        self.JSClick(locator)
        self.sendKeys(locator, textValue)
        time.sleep(5)
        self.sendKeys(locator, Keys.RETURN)
    
    def uploadFile(self, locator, root):
        # self.waitUntilLocatedInDOM(locator)
        # self.scrollToElement(locator)
        self.sendKeys(locator, root)
    
    def getText(self, locator):
        return self.findElement(locator).text
    
    def getTextContent(self, locator):
        return self.findElement(locator).get_attribute("innerText")

    #SCROLL
    def scrollToElement(self, locator):
        try:
            self.waitUntilVisible(locator)
            self.scroll(locator)
        except:
            self.scroll(locator)

    def scroll(self, locator):
            element = self.findElement(locator)
            self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", element)

    # GET TEXT OF A LABEL
    def getLabel(self, locator):
        label = self.findElement(locator)
        return label.get_attribute("textContent")
    #GET VALUE
    def getLabel(self, locator):
        label = self.findElement(locator)
        return label.get_attribute("value")


    #EJEMPLO DE COMO HACER PARA VER LA VISIBILIDAD DE UN ELEMENTO CON EL QUE QUEREMOS INTERACTUAR SI LA PAGINA MANEJA LA VISIBILIDAD NEDIANTE ALGUN ATRIBUTO

    def populateTextField(self, locator, textValue, logger, id, not_populatefields_function=False):
        try:
            self.findElement(locator) # is locator in the DOM?
        except:
            logger.error(f"FAIL-LOCATORERROR: The following locator is not in the DOM: {locator} that corresponds to the field {id}")
            raise Exception('Locator not in the DOM')
        if not_populatefields_function:
            parentVisibility = True
        else:
            parentVisibility = self.checkInputVisibility(locator, logger, 4)
        if parentVisibility:
            self.scrollToElement(locator)
            self.JSClick(locator)
            self.sendKeys(locator, textValue)
            time.sleep(5)
            self.sendKeys(locator, Keys.RETURN)
        else:
            logger.error(f"FAIL-LOCATORERROR_VISIBILITY: The following locator is not visible in the UI: {locator} that corresponds to the field {id}")
            raise Exception('Locator not visible in the UI')

    def checkInputVisibility(self, locator, logger, number_ancestor):
        try:
            parentStyle = self.returnStyle(locator, number_ancestor)
            parentVisibility = "none" not in parentStyle # True is visible / False not visible because of conditional populate  
            if parentVisibility:
                pass
            else:
                logger.info("The parent is not displayed")   
        except:
            logger.info("The parent is not in the DOM")
            parentVisibility = True
        return parentVisibility
        
    def returnStyle(self, locator, number):
        time.sleep(3)
        locatorComplete = locator+ '/ancestor::div[' + str(number) + ']'
        element = self.findElement(locatorComplete)
        style = element.get_attribute('style')
        return style
    
    


    #clases que son importantes:
    # JsExecutor -> driver.execute_script
    # Actions -> para ejecutar una lista de acciones sobnre algun ElementNotInteractableException
    # WebDriverWait -> para esperar x tiempo hasta que se cumpla alguna expected_conditions
    # cambiar de pestaña con driver.switch_to.window(driver.window_handles[tabIndex])
    # cambiar de frame en caso de que haya un html adentro del dom -> con driver switch to frame
    #setear un atributo de un elemento del dom: self.driver.execute_script("arguments[0].setAttribute('data-value', '{}');".format(date), element)