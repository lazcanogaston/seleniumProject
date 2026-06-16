from config.variables import Variable
class Locator:
    loadedLabel = '//label[@for="provincia"]'
    acceptCookies = '//a[@id="cookie_action_close_header"]'
    provinceDropdown = '//select[@id="provincia"]'
    provinceOption = '//option[text()="Valencia"]' #esperar a que este locaor este con attribute selected="selected"
    tramiteDropdown = '//select[@name="tramiteGrupo[0]"]'
    tramiteOption = '//option[contains(text(), "Registro")]'
    acceptBtn = '//input[@id="btnAceptar"]'
    #secondPage
    entryBtn = '//input[@id="btnEntrar"]'
    #third
    passportRB = '//input[@value="PASAPORTE"]'
    passportTextField = '//input[@id="txtIdCitado"]'
    nameTextField = '//input[@id="txtDesCitado"]'
    acceptBTN = '//input[@id="btnEnviar"]'

    validateDataField = f'//SPAN[text()="{Variable.name} - {Variable.passport}"]'
