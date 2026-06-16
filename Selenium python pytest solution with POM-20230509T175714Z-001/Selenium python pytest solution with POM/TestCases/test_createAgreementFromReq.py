import pytest, io
from Config.locators import Locators
from Config.variables import Variables
from Pages.createAgreement import CreateAgreement
from Pages.detailsPage import DetailsPage
from Pages.agreementPage import AgreementPage
from Pages.requestPage import RequestPage
from Pages.signPage import SignIn
from Config.locators import *
from Pages.basePage import BasePage
from Utilities.dataSetsHandler import DataSetHandler
from Utilities.masterData import MasterData
from Utilities.dynamoDB import DynamoDB
from Utilities.logger import Logger
from Pages.mainPage import MainPage
import datetime, time
import json
from selenium.common.exceptions import *


with open("C:\\MMD Test Automation\\Config\\CreateAgreementFromREQ\\dataSet - agreementsNotAvailablesToCreate.json", "r") as jsonFile:
         jsonVar1 = json.load(jsonFile)

with open("C:\\MMD Test Automation\\Config\\CreateAgreementFromREQ\\dataSet - createAgreementFromReq.json", "r") as jsonFile:
       file = json.load(jsonFile)

jsonVar = {
    "testCase":{}
}
jsonVar = DataSetHandler.dsHandler(jsonVar, file)

firstRun = 0
class TestAgreementsCreationFromReq():
    
    @pytest.mark.parametrize("dataSet, dataSetName", eval(DataSetHandler.readDataSet(jsonVar['testCase'])))
    def testValidateAgFieldsFromReq(self, dataSet, dataSetName,  init_driver):
        try:
            global jsonVar
            global firstRun
            name = dataSetName
            logger = Logger._init_logger_txt(name)
            logger.info(dataSet)

            start = datetime.datetime.now()
            driver = init_driver
            name= dataSetName

            logger.info(f"-|-|-|-|-|-|-|-| {dataSetName} Execution started |-|-|-|-|-|-|-|-")
            self.mainPage = MainPage(driver)
            if firstRun == 0:
                signInPage = SignIn(driver)
                signInPage.loginPage(logger, Variables.env, Variables.auto007UserEmail)
                requestPage = self.mainPage.selectRequest(logger)
                firstRun = 1
            else:
                requestPage = RequestPage(driver)
                requestPage.backToRequests(logger)      
            createRequest = requestPage.selectCreateButton(logger)
            createRequest.selectRequest("Legal Support", logger)
            createRequest.waitForPopulateFields(dataSet, name, logger)
            #to run locally
            try:
                reqCreated = createRequest.requestCreateAndPublish(Variables.localFilePath)
                logger.info(f"Request created : {reqCreated}")
            except:
                logger.error("REQ couldn't be created")
                raise Exception("The REQ couldn't be created") #CREAR UNA EXCEPCION PROPIA PARA PODER MANEJAR LO DEL ITEM DE AWS
            if requestPage.submitFromDetailsPage(logger) == False:
                raise Exception("Submit REQ button couldn't be selected.")
            requestPage.refineSearch(reqCreated, logger)
            if requestPage.clickViewDetails(1, logger) == False:
                raise Exception("View details button couldn´t be clicked.")
            if requestPage.clickCreateAgreementFromReq(logger) == False:
                raise Exception("Create Agreement button from REQ couldn´t be clicked.")
            contractShortName = dataSetName.split("_")[0]
            contractLongName = requestPage.contractNamesFromCodes(contractShortName)
            #Verify defaulted agreement == Type of support 
            createAgreement = createRequest
            try:
                #if SHORT NAME de cada uno de los que estan en all other requests, directamente hacer el select agreement
                if (contractShortName == 'BND') or (contractShortName == 'ASN') or (contractShortName == 'DPA') or \
                    (contractShortName == 'LIA') or (contractShortName == 'LCA') or (contractShortName == 'MSOW') or \
                    (contractShortName == 'OCA') or (contractShortName == 'TPA') or (contractShortName == 'SFA') or \
                    (contractShortName == 'SSA') or (contractShortName == 'SBS') or (contractShortName == 'TMA'):
                    try:
                        createAgreement.selectAgreement(contractLongName, logger)
                    except:
                        logger.error("Agreement type couldn't be selected correctly.")
                else:    
                    createAgreement.waitUntilAtributeHasText('//tr[@id="trContractTypes"]//span[@aria-owns="ContractType_listbox"]/span', 'title', contractLongName)
                    logger.info(f"PASS-ASSERTION: Default Contract Type Name : {contractLongName} as expected.")
                    try:
                        createAgreement.JSClick(Locators.selectAgreementNextBtn)
                        logger.info("Contract Category and Contract Type selected successfully")
                    except:
                        logger.error("Next button in create agreement page couldn't be selected correctly")
            except: #entra si falla la linea 78 en donde espero el assertion
                defaultValue= createAgreement.findElement('//tr[@id="trContractTypes"]//span[@aria-owns="ContractType_listbox"]/span').get_attribute("title")
                logger.error(f"FAIL-ASSERTION: Defaulted Contract Type: {defaultValue} and expected was {contractLongName} expected.")
                # if the type of support is not defaulted correctly, choose the correct one.
                createAgreement.selectAgreement(contractLongName, logger)

            time.sleep(7)
            logger.info("\n")
            logger.info("-----------------------------VALIDATIONS--------------------------\n")
            #FIELDS TO VALIDATE IN ALL AGREEMENTS
            #validar en todos los contratos:
            validateInAllAgreements = ['recordNameInput_xpath', 'acqusitionorPMIContractInputYes_xpath', 'acquisitionNameInput_xpath', 'opportunitySelectionInput_xpath', 'sellingCountryInput_xpath', 'clientGroupNameInput_xpath','piiInScopeInputNo_xpath', 'serviceAttributesInput_xpath', 'valueLocalCurrencyNewInput_xpath', 'currencyDescriptionInput_xpath', 'serviceGroupInput_xpath']
            for obj in dataSet:
                objLocatorCopy = obj["locator"]
                if obj["fieldType"] == 4: #description rich text (it is inside an iframe and locator is 0 (which is the index of the iframe in DOM))
                        createAgreement.validateFields(obj["locator"], obj["fieldType"], logger, eval(obj["value"]), 0)
                        continue
                objLocatorCopy = objLocatorCopy.split("Locators.")[1]
                if objLocatorCopy in validateInAllAgreements:
                    if(('RFP_' in name) and ((objLocatorCopy == 'valueLocalCurrencyNewInput_xpath') or (objLocatorCopy == 'currencyDescriptionInput_xpath'))):
                        continue #no se valida en RFP lo relacionado a currency
                    elif (('LCA_' in name) and (objLocatorCopy == 'serviceAttributesInput_xpath')):
                        continue #for LCA those fields are completed but in agreement page they are not validated (doesnt't exist)
                    elif(('OCA_' in name) and ((objLocatorCopy == 'serviceAttributesInput_xpath') or (objLocatorCopy == 'serviceGroupInput_xpath'))):
                        continue #for OCA those fields are completed but in agreement page they are not validated (doesnt't exist)
                    elif (('CCN_' in name) and (objLocatorCopy == 'serviceGroupInput_xpath ')):
                        continue
                    elif(('ASN_' in name) and ((objLocatorCopy == 'sellingCountryInput_xpath') or (objLocatorCopy == 'clientGroupNameInput_xpath') or (objLocatorCopy == 'valueLocalCurrencyNewInput_xpath') or (objLocatorCopy == 'currencyDescriptionInput_xpath') or (objLocatorCopy == 'piiInScopeInputNo_xpath') or (objLocatorCopy == 'serviceAttributesInput_xpath') or (objLocatorCopy == 'serviceGroupInput_xpath'))):
                        continue
                    elif ((('SUB_' in name) or ('SBS_' in name) or ('TMA_' in name) or ('LIA_' in name) or ('DPA_' in name)) and ((objLocatorCopy == 'piiInScopeInputNo_xpath') or (objLocatorCopy == 'serviceAttributesInput_xpath') or (objLocatorCopy == 'serviceGroupInput_xpath'))):
                        continue
                    elif (('TPA_' in name) and ((objLocatorCopy == 'sellingCountryInput_xpath') or (objLocatorCopy == 'clientGroupNameInput_xpath') or (objLocatorCopy == 'piiInScopeInputNo_xpath') or (objLocatorCopy == 'serviceAttributesInput_xpath') or (objLocatorCopy == 'serviceGroupInput_xpath '))):
                        continue
                    #validar valor contra el value del dataset
                    if (objLocatorCopy == 'serviceGroupInput_xpath'): #service group is a multi select value and the input_xpath does not has the value to compare
                        createAgreement.validateFields('Locators.serviceGroupValidationField_xpath', obj["fieldType"], logger, eval(obj["value"]))
                    elif (objLocatorCopy == 'serviceAttributesInput_xpath'): #service attributes is a multi select value and the input_xpath does not has the value to compare
                        createAgreement.validateFields('Locators.serviceAttributeValidationField', obj["fieldType"], logger, eval(obj["value"]))
                    else:
                        if "Variables." in obj["value"]:
                            createAgreement.validateFields(obj["locator"], obj["fieldType"], logger, eval(obj["value"]))
                        else:
                            createAgreement.validateFields(obj["locator"], obj["fieldType"], logger, obj["value"])
            #IF MMS IN DATASET NAME VALIDAR selling country y client name que este completo nomas, sin valor
            #VALIDATE selling country and client group 
            # if ('CR' in dataSetName) or ('FC' in dataSetName) or ('MC' in dataSetName) or ('NC' in dataSetName):
            #     #index 3 is the position of the selling Country dict
            #     createAgreement.validateFields(Locators.sellingCountryInput_xpath, dataSet[3]["fieldType"], logger, eval(dataSet[3]["value"]))
            #      #index 4 is the position of the client group name dict
            #     createAgreement.validateFields(Locators.clientGroupNameInput_xpath, dataSet[4]["fieldType"], logger, eval(dataSet[3]["value"]))
            time.sleep(3)
            #validar contratos que pueden tener NO CLIENT para ver que el campo que habilita los clientes este en 'YES'
            if (('ASN' in name) or ('CCN' in name) or ('LIA' in name) or ('TPA' in name) or ('SUB' in name) or ('SBS' in name) or ('TMA' in name)):
                if createAgreement.findElement(Locators.contractRelatedToOpportunityInput_xpath).get_attribute("title") == 'Yes':
                    logger.info("PASS-ASSERTION: The contract is related to an specific client.")
                else:
                    logger.error("FAIL-ASSERTION: The contract is NOT related to an specific client.")
                    raise Exception("The contract is not related to a client and it should be.")
            #validar que los contratos que tengan NO CLIENT tengan seleccionada la opcion de cliente
            if ('_MMS' in dataSetName):
                if ('NDA' in dataSetName): #it shoudn't be validated if the contract is NDA
                    pass
                else:
                    createAgreement.validateFields('Locators.serviceGroupValidationField_xpath', 3, logger)
                createAgreement.validateFields('Locators.sellingCountryInput_xpath', 2, logger)
                createAgreement.validateFields('Locators.clientGroupNameInput_xpath', 2, logger)
                createAgreement.validateFields('Locators.opportunityIdInput_xpath', 2, logger, eval(dataSet[2]["value"][1])) #validate mms op id
                createAgreement.validateFields('Locators.customerRelationshipInput_xpath', 2, logger) #validate CR
                createAgreement.validateFields('Locators.financialClientInput_xpath', 2, logger) #validate FC
                createAgreement.validateFields('Locators.masterClientInput_xpath', 2, logger) #validate MC
            elif ('CR' in dataSetName):
                createAgreement.validateFields('Locators.customerRelationshipInput_xpath', 2, logger, eval(dataSet[2]["value"][1])) #validate CR
                createAgreement.validateFields('Locators.financialClientInput_xpath', 2, logger) #validate FC
                createAgreement.validateFields('Locators.masterClientInput_xpath', 2, logger) #validate MC
            elif ('FC' in dataSetName):
                createAgreement.validateFields('Locators.financialClientInput_xpath', 2, logger, eval(dataSet[2]["value"][1])) #validate FC
                createAgreement.validateFields('Locators.masterClientInput_xpath', 2, logger) #validate MC
            elif ('MC' in dataSetName):
                createAgreement.validateFields('Locators.masterClientInput_xpath', 2, logger, eval(dataSet[2]["value"][1])) #validate MC
            elif ('NC' in dataSetName):
                createAgreement.validateFields('Locators.newClientInput_xpath', 2, logger, eval(dataSet[2]["value"][1])) #validate MC
            
            #validate file uploaded
            try:
                createAgreement.findElement('//a[contains(@title,".Docx")]')
                logger.info("PASS-ASSERTION: Uploaded file was inherited succesfully")
            except:
                logger.error("FAIL-ASSERTION: Uploaded file wasn't inherited from REQ")

            # por contrato ver cuales son los extras que se autopopulan para validar que el valor no sea vacio (busco directamente el locator y hago el get attribute del value que quiero y veo que sea dif de vacio)
            time.sleep(15)
        except:
            assert False
            f = open("C:\\MMD Test Automation\\Logs\\"+ name +".log","r")
            for line in f.readlines():
                if "FAIL-UNEXECUTED" in line:
                    print("FALLO POR UNEXECUTED") #crear item de aws
        finally:
            logger.info("\n")
            logger.info("-----------------EXCECUTION FINISHED---------------")
            tabsArray = driver.window_handles
            if len(tabsArray) > 1:
                driver.close()
                createAgreement.switchToTab(-1) 

    

    @pytest.mark.parametrize("dataSet, dataSetName", eval(DataSetHandler.readDataSet(jsonVar1['testCase'], 'jsonVar1')))
    def testNoPossibleAssociations(self, dataSet, dataSetName, init_driver):
        try:
            # with open("C:\\MMD Test Automation\\Config\\dataSet - agreementsNotAvailablesToCreate.json", "r") as jsonFile:
            #     jsonVar1 = json.load(jsonFile)
            global firstRun
            name = dataSetName
            logger = Logger._init_logger_txt(name)
            logger.info(dataSet)

            start = datetime.datetime.now()
            driver = init_driver
            name= dataSetName

            logger.info(f"-|-|-|-|-|-|-|-| {dataSetName} Execution started |-|-|-|-|-|-|-|-")
            self.mainPage = MainPage(driver)
            if firstRun == 0:
                signInPage = SignIn(driver)
                signInPage.loginPage(logger, Variables.env, Variables.auto007UserEmail)
                requestPage = self.mainPage.selectRequest(logger)
                firstRun = 1
            else:
                requestPage = RequestPage(driver)
                requestPage.backToRequests(logger)      
            createRequest = requestPage.selectCreateButton(logger)
            createRequest.selectRequest("Legal Support", logger)
            createRequest.waitForPopulateFields(dataSet, name, logger)
            #to run locally
            try:
                reqCreated = createRequest.requestCreateAndPublish(Variables.localFilePath)
                logger.info(f"Request created : {reqCreated}")
            except:
                logger.error("REQ couldn't be created")
                raise Exception("The REQ couldn't be created") #CREAR UNA EXCEPCION PROPIA PARA PODER MANEJAR LO DEL ITEM DE AWS
            if requestPage.submitFromDetailsPage(logger) == False:
                raise Exception("Submit REQ button couldn't be selected.")
            requestPage.refineSearch(reqCreated, logger)
            if requestPage.clickViewDetails(1, logger) == False:
                raise Exception("View details button couldn´t be clicked.")
            if requestPage.clickCreateAgreementFromReq(logger) == False:
                raise Exception("Create Agreement button from REQ couldn´t be clicked.")
            
    
            createAgreement = createRequest
            #validate category type
            createAgreement.validateCategoryTypeCreatingAgreementFromREQ(logger)
            #validate contract type
            for contract in jsonVar1['noAvailablesCT']:
                contractLongName = createAgreement.contractNamesFromCodes(contract)
                createAgreement.validateSelectAgreementFromReq(contractLongName, logger)
        except:
            assert False
        finally:
            tabsArray = driver.window_handles
            if len(tabsArray) > 1:
                driver.close()
                createAgreement.switchToTab(-1)