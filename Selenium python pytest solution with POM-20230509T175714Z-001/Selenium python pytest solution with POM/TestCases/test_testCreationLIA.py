import pytest, io
from Config.locators import Locators
from Config.variables import Variables
from Pages.agreementPage import AgreementPage
from Pages.signPage import SignIn
from Config.locators import *
from Pages.basePage import BasePage
from Pages.mainPage import MainPage
import datetime, time
import json
from selenium.common.exceptions import *


#VERSION VIEJA
#VERSION VIEJA
#VERSION VIEJA
#VERSION VIEJA
#VERSION VIEJA


with open("/home/vsts/work/1/s/Config/dataSet - LIA.json","r") as jsonFile:
      file = json.load(jsonFile)

# with open("C:\\MMD Test Automation\\Config\\dataSet - LIA.json","r") as jsonFile:
#       file = json.load(jsonFile)

jsonVar = {'testCase': {}}
jsonVar = BasePage.datasetHandler(jsonVar, file, None, None, 1)
firstRun = 0
class TestCreationLIA():
    @pytest.mark.parametrize("dataSet, dataSetName", eval(BasePage.readDataSet(jsonVar['testCase'])))
    def testPopulateFields(self, dataSet, dataSetName, run, init_driver):
        start = datetime.datetime.now()
        driver = init_driver
        global jsonVar
        global firstRun
        name= "LIA_"+ dataSetName + "_creation"
        logStringio = io.StringIO()
        logger = BasePage._init_logger(logStringio, logger_name=name)
        check = 'Not Created'
        try:
            logger.info("-|-|-|-|-|-|-|-| LIA Execution started |-|-|-|-|-|-|-|-")
            mainPage = MainPage(driver)
            if firstRun == 0:
                signInPage = SignIn(driver)
                signInPage.loginPageUserTypes(logger, Variables.env, Variables.auto005UserEmail)
                agreementPage = mainPage.selectAgreement(logger)
                firstRun = 1
            else:
                agreementPage = AgreementPage(driver)
                agreementPage.backToAgreements(logger)
            createAgreement = agreementPage.selectCreateButton(logger)
            createAgreement.selectAgreement("License Agreement", logger, "Own")
            createAgreement.waitForPopulateFields(dataSet, name, logger)
            check = createAgreement.createAndPublish("/home/vsts/work/1/s/Resources/prueba 10.docx", logger, 'LIA')

            #to be used locally
            # check = createAgreement.createAndPublish("C:\\prueba 1.docx", logger, 'LIA')

        except (WebDriverException, InvalidElementStateException, Exception) as e:
            logger.exception(f'Exception: {e}')
        finally:
            failedSteps_dict = BasePage.fileCheckerFailed(logStringio)
            passedSteps_dict = BasePage.fileCheckerPassed(logStringio)
            if failedSteps_dict['failed_steps_populate']>0:
                dict_populate = BasePage.failCheckerFailPopulate(logStringio)
                list_attributes = BasePage.checkLocatorFails(dict_populate)
                assertionFails_list = BasePage.fileCheckerAssertions(logStringio, list_attributes)
            else:
                assertionFails_list = BasePage.fileCheckerAssertions(logStringio)
            client,ail = BasePage.clientName(dataSetName)
            if 'LIA' in check:
                logger.info("PASS: Contract: %s created Succesfully", check)
                logger.info("-|-|-|-|-|-|-|-| Execution completed |-|-|-|-|-|-|-|-")
                status = 'PASS'
                end = datetime.datetime.now()
                executionTime = end - start
                BasePage.loadData(logStringio, name, "LIA", ail, client, status, start, end, executionTime, run, failedSteps_dict, passedSteps_dict, check)
                BasePage.loadDataLayout(logStringio, "LIA", run, assertionFails_list, ail, client, "_creation")
            else:
                logger.error("FAIL: The contract wasn't created")
                status = 'FAIL'
                logger.info(f"-|-|-|-|-|-|-|-| Execution failed on {failedSteps_dict['failed_steps']} steps |-|-|-|-|-|-|-|-")
                end = datetime.datetime.now()
                executionTime = end - start
                BasePage.loadData(logStringio, name, "LIA", ail, client, status, start, end, executionTime, run, failedSteps_dict, passedSteps_dict, check)
                BasePage.loadDataLayout(logStringio, "LIA", run, assertionFails_list, ail, client, "_creation")
                assert False  
