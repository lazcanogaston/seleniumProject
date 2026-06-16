import pytest, io
from Config.locators import Locators
from Config.variables import Variables
from Pages.agreementPage import AgreementPage
from Pages.signPage import SignIn
from Config.locators import *
from Utilities.dataSetsHandler import DataSetHandler
from Utilities.dynamoDB import DynamoDB
from Utilities.logger import Logger
from Pages.mainPage import MainPage
import datetime, time
import json
import logging
from selenium.common.exceptions import *


#VERSION NUEVA
#VERSION NUEVA
#VERSION NUEVA
#VERSION NUEVA
#VERSION NUEVA
#VERSION NUEVA

with open("/home/vsts/work/1/s/Config/dataSet Creation - ASN.json","r") as jsonFile:
      file = json.load(jsonFile)

jsonVar = {'testCase': {}}
jsonVar = DataSetHandler.dataSetHandlerLifecycle(jsonVar, file)
firstRun = 0
ct = 'ASN'
class TestCreationASN():
    @pytest.mark.parametrize("dataSet, dataSetName", eval(DataSetHandler.readDataSet(jsonVar['testCase'])))
    def testPopulateFields(self, dataSet, dataSetName, run, init_driver):
        start = datetime.datetime.now()
        driver = init_driver
        global jsonVar
        global firstRun
        global ct
        url = ''
        client_populated = 'N'
        name = ct+'_' + dataSetName + "_creation"
        logStringio = io.StringIO()
        logger = Logger._init_logger_new(name, logStringio)
        check = 'Not Created'
        try:
            logger.info("-|-|-|-|-|-|-|-| {} Execution started |-|-|-|-|-|-|-|-".format(ct))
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
            createAgreement.selectAgreement(Variables.contract_code[ct], logger, "Own")
            createAgreement.waitForPopulateFields(dataSet, name, logger)
            client_populated = 'Y'

            time.sleep(5)
            not_populated = createAgreement.checkPopulatedValues(dataSet, logger)
            if len(not_populated) > 0:
                if 'opportunity_selection' in not_populated.keys():
                    client_populated = 'N'
            
            check = createAgreement.createAndPublish_env(logger, dataSetName)
            if ct in check:
                url = createAgreement.get_current_url()
                logger.info(url)
                # DynamoDB.add_ctcreated_locally(name, check, url)

        except (WebDriverException, InvalidElementStateException, Exception) as e:
            logger.error('FAIL: Execution Interrupted')
            logger.exception(f'Exception: {e}')
            #e.msg #504 Gateway Time-out
        finally:
            failedSteps_dict = Logger.fileCheckerFailed_env(name, logStringio)
            passedSteps_dict = Logger.fileCheckerPassed_env(name, logStringio)
            if failedSteps_dict['failed_steps_populate']>0:
                dict_populate = Logger.failCheckerFailPopulate(logStringio)
                list_attributes = Logger.checkLocatorFails(dict_populate)
                assertionFails_list = Logger.fileCheckerAssertions(logStringio, list_attributes)
            else:
                assertionFails_list = Logger.fileCheckerAssertions(logStringio)
            client,ail = DynamoDB.clientName(dataSetName)
            
            fail_checks = failedSteps_dict['fail_check']
            
            if ct in check and (client_populated == 'Y') and (fail_checks == 0):
                logger.info("PASS-STEP: Contract: %s created Succesfully", check)
            elif ((ct in check) and (client_populated == 'N')):
                logger.error("FAIL-STEP: Contract: %s created without Client", check)
            elif ((ct in check) and (client_populated == 'Y')):
                logger.error("FAIL-STEP: Contract: %s created with different values than the dataSet.", check)
            else:
                logger.error("FAIL-STEP: The contract wasn't created")
            
            if ct in check and (client_populated == 'Y') and (fail_checks == 0):
                logger.info("-|-|-|-|-|-|-|-| Execution completed |-|-|-|-|-|-|-|-")
                status = 'PASS'
                end = datetime.datetime.now()
                executionTime = end - start
                DynamoDB.loadData(logStringio, name, ct, ail, client, status, start, end, executionTime, run, failedSteps_dict, passedSteps_dict, check, url)
                DynamoDB.loadDataLayout(logStringio, ct, run, assertionFails_list, name, ail, client, "_creation")
            else:
                status = 'FAIL'
                logger.info(f"-|-|-|-|-|-|-|-| Execution failed on {failedSteps_dict['failed_steps']} steps |-|-|-|-|-|-|-|-")
                end = datetime.datetime.now()
                executionTime = end - start
                DynamoDB.loadData(logStringio, name, ct, ail, client, status, start, end, executionTime, run, failedSteps_dict, passedSteps_dict, check, url, client_populated)
                DynamoDB.loadDataLayout(logStringio, ct, run, assertionFails_list, name, ail, client, "_creation")
                assert False
