import requests
from Config.variables import *
from Pages.basePage import BasePage

class MasterData():
    
    def masterData(contractCode):
        url = Variables.masterData+"/api/table_attributes?contract="+contractCode+Variables.sprint
        response = requests.get(url)
        return response.json()

    def ctsData():
        url = Variables.masterData+"/api/menu_management?menu=CT"+Variables.sprint
        response = requests.get(url)
        return response.json()

    def get_data():
            contracts = ['SOW-MSOW','TPA','NDA','SFA','MSA','ASN','SSA','SUB','LIA','SBS','RFX',
            'TMA','LCA','OCA','CCN','SCC','DPA','PCG','VAA','RCG','BND','IND','OCS','REQ']
            master={}
            for contract in contracts:
                new = MasterData.masterData(contract)
                master.update({contract:new})
            return master

    def listOfMandatoryFieldsMDW(data, mandatory_type, static_text=False):
        list_mandatory = []
        #fields that never are marked in red
        fieldids_notred = ['accenture_contracting_entity_country', 'acquisition_pmi', 'contract_document_value', 'ail_approval_granted',
        'ail_approval_date', 'ail_approver', 'ail_approver_comments', 'signature_type', 'treasury_legal_status', 'contract_expiry_date_ind']
        for item in data:
            if mandatory_type == 'creation':
                if ((item['section'] != "hidden") and (item['field_information']['mandatory_for_creation'] == 'Y')):
                    label = item['field_information']['attribute_label']
                    list_mandatory.append(((item['attribute_unique_id']).strip(), BasePage.replaceCharacters(label)))
            else:
                if ((item['section'] != "hidden") and (item['field_information']['mandatory_for_creation'] != 'Y')):
                    if ((item['attribute_unique_id']).strip() in fieldids_notred):
                        if static_text:
                            if mandatory_type == 'approval':
                                if ((item['field_information']['mandatory_on_legal_approval'] == 'Y') or (item['field_information']['mandatory_on_ail'] == 'Y')):
                                    label = item['field_information']['attribute_label']
                                    list_mandatory.append(((item['attribute_unique_id']).strip(), BasePage.replaceCharacters(label)))
                            elif (mandatory_type == 'signature'):
                                if ((item['field_information']['mandatory_on_legal_approval'] != 'Y') and (item['field_information']['mandatory_on_ail'] != 'Y')):
                                    if (item['field_information']['mandatory_on_signature'] == 'Y'):
                                        label = item['field_information']['attribute_label']
                                        list_mandatory.append(((item['attribute_unique_id']).strip(), BasePage.replaceCharacters(label)))
                        else:
                            pass
                    else:
                        if mandatory_type == 'approval':
                            if ((item['field_information']['mandatory_on_legal_approval'] == 'Y') or (item['field_information']['mandatory_on_ail'] == 'Y')):
                                label = item['field_information']['attribute_label']
                                list_mandatory.append(((item['attribute_unique_id']).strip(), BasePage.replaceCharacters(label)))
                        elif (mandatory_type == 'signature'):
                            if ((item['field_information']['mandatory_on_legal_approval'] != 'Y') and (item['field_information']['mandatory_on_ail'] != 'Y')):
                                if (item['field_information']['mandatory_on_signature'] == 'Y'):
                                    label = item['field_information']['attribute_label']
                                    list_mandatory.append(((item['attribute_unique_id']).strip(), BasePage.replaceCharacters(label)))
        return list_mandatory

    def fieldsFromSection(data, section_number):
        list_of_fields = []
        list_of_tuples = []
        not_fields = ['ail_static_text', 'ail_approval_notification_text']
        for item in data:
            if ((item['attribute_unique_id']).strip() in not_fields):
                pass
            else:
                if (item['section'] == section_number):
                    label = item['field_information']['attribute_label']
                    list_of_tuples.append((item['row_order'], BasePage.replaceCharacters(label)))
                    list_of_tuples.sort(key=(lambda item: item[0]))
                    list_of_fields = list(map(lambda i: i[1], list_of_tuples))
        
        return list_of_fields

    def sections(data):
        #data = ctsData[CT]
        list_sections_names = []
        list_sections = data['titles']
        index = [*range(0,len(list_sections))]
        for i in index:
            if i<9:
                section = 'Section 0' + str(i+1)
            else:
                section = 'Section ' + str(i+1)
            if (list_sections[i]=='Deliverables and Obligations Discovery AI'):
                pass
            else:
                if ' - ' in list_sections[i]:
                    list_sections[i] = list_sections[i].split(' - ')[0]
                name = section + ' - ' + list_sections[i]
                list_sections_names.append(name)
        return list_sections_names

    # gets all mandatory on creation fields from the master data and returns the labels list
    def getAllMandatoryOnCreationFields(data, contract):
        mandatoryOnCreationFieldsList = []
        fields_to_be_ignored = ['opportunity_selection', 'contract_related_to_opportunity', 'contract_code', 'request_code', 'acquisition_pmi']
        if contract == 'OCS':
            fields_to_be_ignored_OCS = ['opportunity_id', 'total_contract_value_usd', 'total_contract_value_local', 'opportunity_currency', 
            'payment_terms', 'mms_close_date', 'country_name', 'client_group', 'market_unit', 'market', 'other_party_legal_entity_address', 
            'client_project_manager_first_name', 'client_project_manager_email', 'client_country_name', 'reseller_contact_name', 'reseller_contact_email']
            fields_to_be_ignored = list(set(fields_to_be_ignored + fields_to_be_ignored_OCS))
        for item in data:
            if item['attribute_unique_id'] not in fields_to_be_ignored:
                if item['section'] != "hidden" and item['attribute_unique_id'] != "opportunity_selection" and item['attribute_unique_id'] != "contract_related_to_opportunity":
                    if 'Boolean' in item['field_information']['attribute_type']:
                        continue
                    else:
                        if item['field_information']['mandatory_for_creation'] == "Y" or item['field_information']['mandatory_for_creation'] == "Y (if visible)":
                            label = item['field_information']['attribute_label']
                            char = BasePage.replaceCharacters(label)
                            mandatoryOnCreationFieldsList.append(char)
                        if (contract == 'IND') or (contract == 'VAA'):
                            if item['field_information']['mandatory_on_legal_approval'] == "Y":
                                label = item['field_information']['attribute_label']
                                char = BasePage.replaceCharacters(label)
                                mandatoryOnCreationFieldsList.append(char)
        return mandatoryOnCreationFieldsList

    def getContractDocumentsLabels(data):
        contractDocumentsLabelList = []
        for item in data:
            if item['field_information']['attribute_type'] == "Document Upload (drag and drop single file)":
                label = item['field_information']['attribute_label']
                char = BasePage.replaceCharacters(label)
                if 'UPLOAD PRIMARY CONTRACT' != char:
                    contractDocumentsLabelList.append(char)
        return contractDocumentsLabelList