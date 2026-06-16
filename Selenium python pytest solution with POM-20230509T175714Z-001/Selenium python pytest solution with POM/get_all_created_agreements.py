import boto3
from boto3.dynamodb.conditions import Key
import json
import os
from dotenv import load_dotenv

from Config.config import TestData
from Utilities.dynamoDB import DynamoDB

contracts = ["a", "b", "b", "d", "e", "f", "g", "h"]


def write_file():
    if TestData.executionAgent == 'chromeLocal':
        path = 'C:\\SELENIUM SOLUTION\\Config\\'
    elif TestData.executionAgent == 'chromeAWS':
        path = '/home/vsts/work/1/s/Config/'
    created_cts_dict = {}
    for ct in contracts:
        created_cts_dict.update(DynamoDB.get_contract_code_creation(ct))

    with open(f'{path}contractsCreated.json', 'w') as file:
            json.dump(created_cts_dict, file, indent=2)#dump -> from dict to a json file / dumps -> from dict to string
    print('done created agreements list')

write_file()