import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError
from Config.variables import Variables
from boto3.dynamodb.conditions import Key
from boto3.dynamodb.conditions import Attr
import json
import os
from dotenv import load_dotenv

load_dotenv()
class DynamoDB():

#Every time I have to interact with an AWS service -> 1- first access to the resourse (dynamoDB for example), 2 if it is dynamo, access to the table, then query 
    
    #EL OS.GETENV() SE UTILIZA PARA HACER REFERENCIA A LAS VARIABLES DE ENTORNO. 
    #DE MANERA LOCAL, LAS VARIABLES DE ENTORNO LAS MANEJAMOS DESDE EL ARCHIVO .env Y CON from dotenv import load_dotenv ACCEDEMOS.
    # CORRIENDO EN PIPELINE, HAY QUE AGREGAR LAS VARIABLES DE ENTORNO DESDE EL PIPELINE -> y desde el yml, se llama a esas variables y se pueden acceder con os.getenv('aws_access_key_id'),
    def get_contract_code_creation(contract):
        dynamodb = boto3.resource('dynamodb',
        aws_access_key_id= os.getenv('aws_access_key_id'),
        aws_secret_access_key= os.getenv('aws_secret_access_key'),
        region_name= os.getenv('region_name'))
        number = DynamoDB.runs()
        response = dynamodb.Table('48176_DEV_MMD_ReportsQA').query(
        KeyConditionExpression=Key('run').eq(f'{Variables.env}_{number}') & Key('code').begins_with(contract), 
        FilterExpression=Attr('test').eq('creation') & Attr('status').ne('FAIL'))
        cts_dict = {}
        for item in response['Items']:
            cts_dict.update({item['code']: (item['contract_code'], item['contract_url'])})
        return cts_dict
    
    def runs():
        dynamodb = boto3.resource('dynamodb',
        aws_access_key_id='dsadasdas',
        aws_secret_access_key='dasdasdasdas',
        region_name="us-east-2"
        )

        table = dynamodb.Table('tests_logs')
        item = table.get_item(Key={'run': 'counter' , 'code': 'runs_counter'})['Item']['amount']
        item=int(item)+1
        print(item)
        response = table.update_item(
            Key={
                'run':'counter',
                'code': 'runs_counter'
            },
            ExpressionAttributeNames={
                '#amount':'amount',
            },
            ExpressionAttributeValues={
                ':newValue' : str(item),
            },
            UpdateExpression=f'SET #amount = :newValue',
            ReturnValues='UPDATED_NEW'
        )
        return item

    def loadData(logStringio, name, contract, ail, client, status, start, end, executionTime, number, failedSteps_dict, passedSteps_dict, code, list_of_dicts):
        dynamodb = boto3.resource('dynamodb',
        aws_access_key_id='AKIA6CHNJKRAM6X4HJWO',
        aws_secret_access_key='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',
        region_name="us-east-2"
        ) 
        table = dynamodb.Table('tests_logs')
        item = {
            'run': 'PRDFIX_'+ str(number),
            'code': name,
            'contract': contract,
            'ail_type': ail,
            'client_type': client,
            'start': start.strftime("%d/%m_%X"),
            'end': end.strftime("%d/%m_%X"),
            'execution_time': str(executionTime.total_seconds()),
            'status': status,
            'log': logStringio.getvalue(),
            'manual_effort': '20',
            'failed_steps': str(failedSteps_dict['failed_steps']),
            'failed_steps_assertions': str(failedSteps_dict['failed_steps_assertions']),
            'failed_steps_populate': str(failedSteps_dict['failed_steps_populate']),
            'locator_error': str(failedSteps_dict['locator_error']),
            'masterdata_error': str(failedSteps_dict['masterdata_error']),
            'unexecuted': str(failedSteps_dict['unexecuted']),
            'passed_steps': str(passedSteps_dict['passed_steps']),
            'passed_steps_assertions': str(passedSteps_dict['passed_steps_assertions']),
            'contract_code': code,
            'executed_steps': str(failedSteps_dict['failed_steps'] + passedSteps_dict['passed_steps'])
        }
        table.put_item(Item=item)

        for dict_fail in list_of_dicts:
            table_assertion = dynamodb.Table('failuresLogs')
            item = {
                'run': 'PRDFIX_'+ str(number),
                'contract': contract,
                'test' : contract + '_' + client + '_' + ail + '_' + dict_fail["attribute"],
                'failure_type': dict_fail["type"],
                'attribute': dict_fail["attribute"],
                'step_description': dict_fail["description"],
                'analysis_result': 'Pending',
                'ado_bug': '-',
                'label_master_data': dict_fail["label_masterdata"],
                'label_mmd': dict_fail["label_mmd"],
                'assertion_error_type': dict_fail["error_type"]
            }
            table_assertion.put_item(Item=item)

    def clientName(dataSetName):
        list = dataSetName.split('_')
        if list[0] == 'mms':
            client = list[0] + list[1] + list[2]
            if list[3] == 'no':
                ail = list[3] + list[4]
            else:
                ail = list[3] + list[4] + list[5]
        else:
            client = list[0] + list[1]
            if list[2] == 'no':
                ail = list[2] + list[3]
            else:
                ail = list[2] + list[3] + list[4]
        return client,ail

    def get_datasets(dataset):
        dynamodb = boto3.resource('dynamodb', region_name='us-east-2', aws_access_key_id="AKIA6CHNJKRAM6X4HJWO", aws_secret_access_key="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")
        table = dynamodb.Table('datasets')
        try:
            response = table.get_item(Key={'dataset': dataset})
        except ClientError as e:
            print(e.response['Error']['Message'])
        else:
            return response['Item']
        
    
    