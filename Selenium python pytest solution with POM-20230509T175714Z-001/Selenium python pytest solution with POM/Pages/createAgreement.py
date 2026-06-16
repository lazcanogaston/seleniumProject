import time
from Pages.basePage import BasePage
from Utilities.dataSetsHandler import DataSetHandler
from Utilities.masterData import MasterData
from Utilities.dynamoDB import DynamoDB
from Utilities.logger import Logger
from Config.locators import *
from Config.variables import *
import logging
from selenium.common.exceptions import *
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
import datetime
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait
from datetime import date


class CreateAgreement(BasePage):
    def __init__(self, driver):
        super().__init__(driver)

    def getCtsDropdownValues(self, validationList, logger, attributeUniqueId):
        values = self.getSelectDropdownValues(Locators.contractTypeDropdown, Locators.contractTypeDropdownListValues)
        listsAreEqual = self.compareDropdownLists(values, validationList, logger, attributeUniqueId)
        return listsAreEqual
    
    def getSelectDropdownValues(self, locatorDropdown, locatorDropdownValues):
        time.sleep(2)
        try:
            #values without spaces
            self.JSClick(locatorDropdown)
            #self.wait.until(EC.visibility_of_element_located((By.XPATH, locatorDropdownValues)))
            list_values_blank = self.getListofValues(locatorDropdownValues)
            print(list_values_blank)
        except:
            list_values_blank = []
        return list_values_blank

    def compareDropdownLists(self, list1, list2, logger, attributeUniqueId):
        list1 = list(map(lambda i: i.upper(), list1))
        list2 = list(map(lambda i: i.upper(), list2))
        #Elements from list1(MMD) that are not in list2(MDW)
        result_extra = [item for item in list1 if item not in list2]
        #Elements from list2(MDW) that are in list1(MMD)
        #result = [item for item in list2 if item in list1]
        #Elements from list2(MDW) that are not in result
        result_missing = [item for item in list2 if item not in list1]
        if((len(result_extra)==0) and (len(result_missing)==0)):
            logger.info("PASS: {} fields' dropdown values match the master data --> {}".format(attributeUniqueId, list1))
            return True
        else:
            if (len(result_extra)>0):
                logger.error("Some {} fields' dropdown values from MMD are not in the master data: {} \nList of extra values --> {}".format(attributeUniqueId, len(result_extra), result_extra))
            if (len(result_missing)>0):
                logger.error("Some {} fields' dropdown values from the master data are missing from MMD: {} \nList of missing values --> {}".format(attributeUniqueId, len(result_missing), result_missing))
            #logger.exception("FAIL ASSERTION: {} fields' dropdown values don't match the master data".format(attributeUniqueId))
            return False

    def populateDatePicker(self, locator, date):
        currentDate = datetime.datetime.now()
        today = str(currentDate.year) + "/" + str(currentDate.month-1) + "/" + str(currentDate.day)
        calendar_locator = locator.split('"')[1]
        calendar = calendar_locator.lstrip('tr')
        self.scrollToElement(locator)
        self.JSClick(locator)
        time.sleep(3)
        element = self.findElement('//div[@id="{}_dateview"]//a[@data-value="{}"]'.format(calendar,today))
        self.driver.execute_script("arguments[0].setAttribute('data-value', '{}');".format(date), element)
        self.driver.execute_script("arguments[0].click();", element)
        time.sleep(3)

def populateFieldWithSpecificValue(self, locator, option):
        self.scrollToElement(locator)
        time.sleep(2)
        self.findElement(locator).clear()
        time.sleep(2)
        self.JSClick(locator)
        self.sendKeys(locator, option)
        time.sleep(5)
        value = self.dropdown_value(locator, option)
        self.JSClick(value)
        #self.click(value)

def refineSearch(self, searchValue, logger):
        try:  
            self.waitUntilVisible(Locators.refineSearch)
            self.clearTextField(Locators.refineSearch)
            self.populateTextField(Locators.refineSearch, searchValue)
            logger.info(f"Table filtered by: {searchValue} correctly.")
        except:
            logger.error(f"Table couldn't be filtered by: {searchValue}.")
            raise Exception()

def populateFields(self, dataSet, fileName, logger):
        for testCase in dataSet:
            if testCase['fieldType'] == 1:
                try:
                    if "Variables" in testCase['value']:
                        self.populateTextField(eval(testCase['locator']), eval(testCase['value']))
                        logger.info('PASS: Textbox filled with following value: %s', eval(testCase['value']))
                    else:
                        self.populateTextField(eval(testCase['locator']), testCase['value'])
                        logger.info('PASS: Textbox filled with following value: %s', testCase['value'])
                except:
                    logger.exception('FAIL-POPULATEFIELDS: Not able to fill Textbox with following value: %s', testCase['value'])
            elif testCase['fieldType'] == 2:
                try:
                    self.populateFieldWithSpecificValue(eval(testCase['locator']), eval(testCase['value']))
                    self.checkvalue(eval(testCase['locator']), eval(testCase['value']))
                    logger.info('PASS: Dropdown filled with following value: %s, in the first try', eval(testCase['value']))
                except:
                    try:
                        self.populateSingleSelectDropdown(eval(testCase['locator']), eval(testCase['value']))
                        self.checkvalue(eval(testCase['locator']), eval(testCase['value']))
                        logger.info('PASS: Dropdown filled with following value: %s, in the second try', eval(testCase['value']))
                    except:
                        logger.exception('FAIL-POPULATEFIELDS: Not able to fill Dropdown with following value: %s', eval(testCase['value']))
            elif testCase['fieldType'] == 3: 
                pass