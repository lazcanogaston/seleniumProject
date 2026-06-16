from Config.locators import Locators
from Pages.basePage import BasePage
from Pages.createAgreement import CreateAgreement


class AgreementPage(BasePage):
    def __init__(self, driver):
        super().__init__(driver)
    
    def selectCreateButton(self, logger):
        try:
            self.wait.until(EC.visibility_of_element_located((By.XPATH, '//input[@name="attCombo_input"]')))
            logger.info('The Agreements page is loaded')
            try:
                self.JSClick(Locators.createButton)
                logger.info("PASS: Create button pressed correctly")
                createAgreement = CreateAgreement(self.driver)
            except:
                logger.exception("FAIL-UNEXECUTED: Create button could not be pressed")
                createAgreement = None
        except:
            logger.exception('FAIL-UNEXECUTED: The Agreements page took to long to load')
            createAgreement = None
            raise Exception('The page took to long to load')
        finally:
            return createAgreement