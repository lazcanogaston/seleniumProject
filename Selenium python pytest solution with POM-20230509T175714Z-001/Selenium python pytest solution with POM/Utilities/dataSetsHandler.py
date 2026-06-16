from copy import deepcopy

from Config.variables import Variables

class DataSetHandler():
    def dataSetHandlerLifecycle(obj, file):
        #HANDLER ALL ITERATIONS + 1 CLIENT FOR SMOKE TEST
        #HANDLER FOR CREATION / APPROVAL / SIGNATURE
        if (file['test_id']!='OCS') and (file['test_id']!='VAA'):
            for a in file.keys():
                if (a != 'test_type') and (a != 'test_id'):
                    if Variables.mms_available:
                        obj['testCase'].update({a: file[a]})
                    else:
                        if (a.startswith('mms_opportunity_id')):
                            continue
                        else:
                            obj['testCase'].update({a: file[a]})
        else:
            for a in file.keys():
                if (a != 'test_type') and (a != 'test_id'):
                    obj['testCase'].update({a: file[a]})
        print(obj['testCase'].keys())
        return obj
    
    def dataSetHandlerManual(obj, file):
        ail = [{}]
        contracts = ["NDA","SOW", "MSOW", "TPA", "MSA", "LCA", "CCN", "SSA", "DPA", "SUB", "BND", "OCA", "SFA", "SBS", "TMA", "OCS"]
        contracts1 = ["PCG", "IND"]
        contracts2 = ["ASN", "LIA", "SCC"]
        ail2 = [("no_ail", '[No Value]'), ("ail_full_review", "AIL Full Review")]
        ail3 = [("no_ail", '[No Value]'), ("ail_fast_track", 'AIL Fast Track Review'), ("ail_full_review", "AIL Full Review")]
        noail = [("no_ail", '[No Value]')]
        DataSetHandler.createDict(ail[0], contracts, ail3)
        DataSetHandler.createDict(ail[0], contracts1, noail)
        DataSetHandler.createDict(ail[0], contracts2, ail2)
        keys = list(file['testCase'].keys())
        for item in keys:
            cod = item.split('_')[0]
            for ailtype, ailname in ail[0][cod]:
                key = item + '_' + ailtype
                obj["testCase"][key] = deepcopy(file["testCase"][item])
                obj["testCase"][key][0]["ail"] = ailname
        return obj
        
    def readDataSet(dataSetJSON, json='jsonVar'):
        dataSetRead = '['
        for testCase in dataSetJSON:
            dataSetRead = dataSetRead+"(" + json + "['testCase']["+"'"+testCase+"'],'"+testCase+"'), "
            # Crea la tupla: valor: array de campos a completar - clave: nombre de la iteracion (MMS OPP ID_No Ail)
        dataSetRead = dataSetRead[:-2]#le saca la coma y el espacio finales de la linea 346
        dataSetRead = dataSetRead+']'
        # Retorna un array con las tuplas que crea
        # [(jsonVar['testCase']['No AIL_New Client_QA'],'No AIL_New Client_QA')]
        return dataSetRead
        
    # def readDataSet(dataSetJSON, json='jsonVar'):
        # dataSetRead = '['
        # for testCase in dataSetJSON:
        #     dataSetRead = dataSetRead+"(jsonVar1['testCase']["+"'"+testCase+"'],'"+testCase+"'), "
        #     # Crea la tupla: valor: array de campos a completar - clave: nombre de la iteracion (MMS OPP ID_No Ail)
        # dataSetRead = dataSetRead[:-2]
        # dataSetRead = dataSetRead+']'
        # # Retorna un array con las tuplas que crea
        # # [(jsonVar['testCase']['No AIL_New Client_QA'],'No AIL_New Client_QA')]
        # return dataSetRead

    def readDataSet2(contracts):
        dataSetRead = '['
        for contract in contracts:
            dataSetRead = dataSetRead+"(jsonVar['contracts']['"+contract+"']['testCase']['mandatoryOnCreationValidation_QA'],'"+contract+"'), "
            # Crea la tupla: valor: array de campos a completar - clave: nombre de la iteracion (MMS OPP ID_No Ail)
        dataSetRead = dataSetRead[:-2]
        dataSetRead = dataSetRead+']'
        # Retorna un array con las tuplas que crea
        # [jsonVar['contracts']['TPA']['testCase']['mandatoryOnCreationValidation_QA'],'SOW')]
        print(dataSetRead)
        return dataSetRead

    def datasetHandlerOld(obj, file, client,ail, dummy):
        updatedData = []
        if dummy == 1 :
            for a in file.keys():
                if a != 'dataset':
                    for b in file[a].keys():
                        obj['testCase'].update({a+"_"+b+"_": file[a][b]})
        else:
            updatedData = file[client][ail]
            obj['testCase'].update({client+"_"+ail: updatedData})
        print(obj)
        return obj
    "AIL Full Review_Customer Relationship_QA"

    def datasetHandler(obj, file):
        for status in file.keys():
            if status != 'dataset': #creation, approval, signature
                for client_type in file[status].keys(): #customer relationship, no client, etc
                    for ail_type in file[status][client_type].keys(): # no ail, full review, fast track
                        obj['testCase'].update({status+"_"+client_type+"_"+ail_type: file[status][client_type][ail_type]})
        return obj

    def dataSetHandlerFullySignedFullReview(obj, file):
        ail = [{}]
        contracts = ["NDA","SOW", "MSOW", "TPA", "MSA", "LCA", "CCN", "SSA", "DPA", "SUB", "OCA", "SFA", "SBS", "TMA", "OCS", "ASN", "LIA", "SCC"]
        ailFullReview = [("ail_full_review", "AIL Full Review")]
        DataSetHandler.createDict(ail[0], contracts, ailFullReview)
        keys = list(file['testCase'].keys())
        for item in keys:
            cod = item.split('_')[0]
            for ailtype, ailname in ail[0][cod]:
                key = item + '_' + ailtype
                obj["testCase"][key] = deepcopy(file["testCase"][item])
                obj["testCase"][key][0]["ail"] = ailname
        return obj
    
    def createDict(dictail, contractlist, value):
        for code in contractlist:
            dictail.update({code: value})  

    def dataSetHandlerMMS(obj, file):
        listofCTs = [
            ('SOW', 'Statement of Work', 'Own'), ('MSOW', 'Master Statement of Work', 'Own'),
            ("ASN", "Contract Assignment or Novation", "Own"), ("BND", "Binding Proposal", "Own"),
            ("CCN", "Contract Change", "Own"), ("DPA", "Data Processing Agreement", "Own"),
            ("TPA", "Other Third Party Agreement", "Own"), ("LCA", "Local Country Agreement", "Own"), 
            ("LIA", "License Agreement", "Own"), ("MSA", "Master Services Agreement", "Own"), 
            ("NDA", "Non Disclosure Agreement", "Own"), ("OCA", "Other Client Agreement", "Own"), 
            ("PCG", "Parent Company Guarantee", "Own"), ("RFX", "RFP or Client Proposal", "Own"), 
            ("SBS", "Subcontract SOW", "Own"), ("SCC", "EEA Standard Contractual Clauses", ""), 
            ("SFA", "Short Form Standalone Services Agreement", "Own"), ("SSA", "Standalone Services Agreement", "Own"), 
            ("SUB", "Subcontract", "Own"), ("TMA", "Teaming Agreement", "Own")
        ]
        keys = list(file['testCase'].keys())
        key = keys[0]
        base_dict = deepcopy(file["testCase"][key])
        for item in listofCTs:
            name = item[0] + '_' + key
            obj["testCase"][name] = deepcopy(base_dict)
            obj["testCase"][name][0]["contract_type"] = item[1]
            obj["testCase"][name][0]["type_of_paper"] = item[2]
        return obj

    def dsHandler(obj, file): #DEBERIAN FALLAR LAS ULTIMAS 4 POR NO PODER SELECCIONAR EL AGREEMENT
        listofCT = [
            #(codigo, nombre, type of support en req, lista de clientes) client list: ['CR','FC','MC','MMS','NC']
            # ('MSA', 'Master Services Agreement', 'Master Services Agreement (MSA)', ['CR','FC','MC','MMS','NC']),
            # ('NDA','Non-Disclosure Agreement', 'Non-Disclosure Agreement (NDA)', ['CR','FC','MC','MMS','NC']), 
            # ('CCN','Contract Change', 'Raise Contract Change', ['CR','FC','MC','MMS','NC']),
            # ('RFP','RFP or Client Proposal', 'RFP or Client Proposal', ['CR','FC','MC','MMS','NC']),
            # ('SOW','Statement of Work', 'Statement of Work (SOW)', ['CR','FC','MC','MMS','NC']),
            # ('SUB','Subcontract', 'Subcontract', ['CR','FC','MC','MMS','NC']),
            # ('MSOW', 'Master Statement of Work', 'All Other Requests', ['CR','FC','MC','MMS','NC']),
            # ('SOW', 'Statement of Work', 'All Other Requests', ['CR','FC','MC','MMS','NC']),
            # ('LCA', 'Local Country Agreement', 'All Other Requests', ['CR','FC','MC','MMS','NC']),
            # ('SSA', 'Standalone Services Agreement', 'All Other Requests', ['CR','FC','MC','MMS','NC']),
            # ('OCA', 'Other Client Agreement', 'All Other Requests', ['CR','FC','MC','MMS','NC']),
            # ('SFA', 'Short Form Standalone Services Agreement', 'All Other Requests', ['CR','FC','MC','MMS','NC']),
             ('ASN', 'Contract Assignment or Novation', 'All Other Requests', ['CR','FC','MC'])#,
            # ('SBS', 'Subcontract SOW', 'All Other Requests', ['CR','FC','MC','MMS','NC']),
            # ('TMA', 'Teaming Agreement', 'All Other Requests', ['CR','FC','MC','MMS','NC']),
            # ('TPA', 'Other Third Party Agreement', 'All Other Requests', ['CR','FC','MC','MMS','NC']),
            # ('BND', 'Binding Proposal', 'All Other Requests', ['CR','FC','MC','MMS','NC']),
            # ('LIA', 'License Agreement', 'All Other Requests', ['CR','FC','MC','MMS','NC']),
            # ('DPA', 'Data Processing Agreement', 'All Other Requests', ['CR','FC','MC','MMS','NC'])
        ]
        
        keys = list(file['testCase'].keys()) #type of support (agreement), client type, base
        typeOfSupport = keys[0]
        list_supports = DataSetHandler.get_listOfKeys(file["testCase"][typeOfSupport]) #lista de supports del data set
        clientType = keys[1]
        list_clients = DataSetHandler.get_listOfKeys(file["testCase"][clientType]) #lista de clientes del dataset
        base = keys[2] #lista de diccionarios (ya listo para agregar al json final)
        for item in listofCT:
            index1 = list_supports.index(item[2]) #en el json los type of support tienen que estar igual que en el index 2 de la tupla listOfCTS
            for i in item[-1]: #accede al ultimo elemento de la tupla y recorre la lista de clientes que tiene ese contrato
                name = item[0] + '_' + i
                new_list_support = deepcopy(file["testCase"][typeOfSupport][index1][item[2]]) #lista con los campos a llenar x type of support
                index2 = list_clients.index(i)
                new_list_client = deepcopy(file["testCase"][clientType][index2][i]) #lista con los campos a llenar x tipo de cliente
                new_list = new_list_support + new_list_client + deepcopy(file["testCase"][base])
                obj["testCase"][name] = new_list
                obj["testCase"][name][0]["value"] = "Create " + name.replace("_", " ") + " from REQ." #El primer campo del data set dentro de cada objeto de la lista de cada type of support, tiene que ser el request name
                if item[0] == 'NDA':
                    obj["testCase"][name].pop(-1) #delete service group
                    obj["testCase"][name].pop(-1) #delete service attributes applicable
                    obj["testCase"][name].pop(-1) #delete currency description
                    obj["testCase"][name].pop(-1)# delete currency value
                if i == 'NC':
                    obj["testCase"][name].pop(10) #DELETE TOWER
                if ((i == 'MMS') and (item[0] != 'NDA')):
                    obj["testCase"][name].pop(-1)#delete service group
                if item[0] == 'RFP':
                    rfpDate = {
                        "fieldType": 5,
                        "locator": "Locators.clientRFPSubmissionDateCalendar_xpath",
                        "value": "Variables.dateTime1"
			        }
                    obj["testCase"][name].append(rfpDate)
        return obj

    def get_listOfKeys(list_of_dicts):
        list_of_keys = list(map(lambda i: list(i.keys())[0], list_of_dicts))
        return list_of_keys  