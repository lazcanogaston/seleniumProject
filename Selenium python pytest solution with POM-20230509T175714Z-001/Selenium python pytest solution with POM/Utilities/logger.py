import logging

from Config.config import TestData

class Logger():
    def _init_logger_new(name, logStringio):
        if TestData.executionAgent == "chromeLocal":
            #logger = Logger._init_logger(logStringio, logger_name=name)
            Logger._init_logger_txt(name)
            logger = logging.getLogger('name_%s' % name)
        else:
            #chromeAWS
            logger = Logger._init_logger(logStringio, logger_name=name)
        return logger

    def _init_logger(log_stringio_obj, logger_name):
        logger = logging.getLogger(logger_name)
        logger.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s: %(levelname)s: %(message)s')
        io_log_handler = logging.StreamHandler(log_stringio_obj)
        io_log_handler.setFormatter(formatter)
        logger.addHandler(io_log_handler)
        return logger

    def _init_logger_txt(fileName):
        logger = logging.getLogger('name_%s' % fileName)  #1
        logger.setLevel(logging.INFO)  #2
        handler = logging.FileHandler("C:\\SELENIUM SOLUTION\\Logs\\"+ fileName +".log") #3
        handler.setLevel(logging.INFO)  #4
        formatter = logging.Formatter('%(asctime)s: %(levelname)s: %(message)s') #5
        handler.setFormatter(formatter)  #6
        logger.addHandler(handler)  #7
        return logger

    def fileChecker(stringIo, keyword):
        found = 0
        datafile = stringIo.getvalue() #obtiene el log
        for line in str(datafile).splitlines(): #convierte en string y splitea en lineas
            if keyword in line:
                found = found +1     
        return found

    def fileChecker_txt(fileName, keyword):
        found = 0
        with open("C:\\MMD Test Automation\\Logs\\"+ fileName +".log") as f:
            datafile = f.readlines()
        for line in datafile:
            if keyword in line:
                found = found +1
        return found

    def fileCheckerAssertions(stringIo):
            list_of_dicts = []
            datafile = stringIo.getvalue() #obtiene el log
            for line in str(datafile).splitlines(): #convierte en string y splitea en lineas
                dict_assertions = {}
                if 'FAIL-ASSERTIONS:' in line:
                    list_line = line.split(": ")
                    list_line_attribute = list_line[3].split(" ")
                    list_line_labels = list_line[-1].split("] != [")
                    dict_assertions["type"] = 'assertion'
                    dict_assertions["attribute"] = list_line_attribute[0]
                    dict_assertions["description"] = line
                    dict_assertions["label_masterdata"] = list_line_labels[0].lstrip("[")
                    dict_assertions["label_mmd"] = list_line_labels[1].rstrip("]")
                    dict_assertions["error_type"] = list_line_attribute[-1]
                    list_of_dicts.append(dict_assertions)
                elif 'FAIL-LOCATORERROR:' in line:
                    list_line = line.split(" ")
                    dict_assertions["type"] = 'locator'
                    dict_assertions["attribute"] = list_line[-1]
                    dict_assertions["description"] = line
                    dict_assertions["label_masterdata"] = ''
                    dict_assertions["label_mmd"] = ''
                    dict_assertions["error_type"] = ''
                    list_of_dicts.append(dict_assertions)
            return list_of_dicts

    def fileCheckerFailed(stringIo):
        dict_failed = {}
        dict_failed['failed_steps'] = Logger.fileChecker(stringIo, 'FAIL')
        dict_failed['failed_steps_assertions'] = Logger.fileChecker(stringIo, 'FAIL-ASSERTIONS:')
        dict_failed['failed_steps_populate'] = Logger.fileChecker(stringIo, 'FAIL-POPULATEFIELDS:')
        dict_failed['locator_error'] = Logger.fileChecker(stringIo, 'FAIL-LOCATORERROR:')
        dict_failed['masterdata_error'] = Logger.fileChecker(stringIo, 'FAIL-MASTERDATA:')
        dict_failed['unexecuted'] = Logger.fileChecker(stringIo, 'FAIL-UNEXECUTED:')
        return dict_failed
    
    def fileCheckerPassed(stringIo):
        dict_passed = {}
        dict_passed['passed_steps'] = Logger.fileChecker(stringIo, 'PASS')
        dict_passed['passed_steps_assertions'] = Logger.fileChecker(stringIo, 'PASS-ASSERTIONS:')
        return dict_passed