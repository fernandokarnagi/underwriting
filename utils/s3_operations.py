"""
S3 operations utility module for multi-agent loan underwriting workshop.

This module provides functions to set up S3 resources and simulate different
production data sources that would typically come from various systems:
- Loan origination database
- Document processing results (BDA)
- Banking/CDR APIs
- Credit bureau APIs
"""

import boto3
import json
import uuid
from typing import Dict, Optional
from botocore.exceptions import ClientError


def setup_workshop_s3_bucket(bucket_name: Optional[str] = None) -> str:
    """
    Create S3 bucket for workshop and upload all sample data sources.
    
    Args:
        bucket_name: Optional bucket name. If None, generates unique name.
        
    Returns:
        str: The created bucket name
        
    Raises:
        Exception: If bucket creation fails
    """
    if bucket_name is None:
        bucket_name = f"workshop-multi-agent-{uuid.uuid4().hex[:8]}"
    
    s3_client = boto3.client('s3')
    
    try:
        # Create bucket
        s3_client.create_bucket(Bucket=bucket_name)
        print(f"Created S3 bucket: {bucket_name}")
        
        # Create folder structure by uploading placeholder objects
        folders = [
            'applications/',
            'bda-results/',
            'bank-data/',
            'credit-reports/'
        ]
        
        for folder in folders:
            s3_client.put_object(
                Bucket=bucket_name,
                Key=folder,
                Body=b''
            )
        
        print(f"Created folder structure in bucket: {bucket_name}")
        return bucket_name
        
    except ClientError as e:
        if e.response['Error']['Code'] == 'BucketAlreadyExists':
            print(f"Bucket {bucket_name} already exists, using existing bucket")
            return bucket_name
        else:
            raise Exception(f"Failed to create S3 bucket: {e}")


def upload_sample_data(bucket_name: str, application_id: str) -> Dict[str, str]:
    """
    Upload sample JSON files to S3 in organized folders and return S3 URIs.
    
    Args:
        bucket_name: S3 bucket name
        application_id: Unique application identifier
        
    Returns:
        Dict[str, str]: Dictionary mapping data type to S3 URI
    """
    from sample_data import (
        get_application_details,
        get_payslip_bda_result,
        get_bank_statement_bda_result,
        get_credit_report_data
    )
    
    s3_client = boto3.client('s3')
    s3_uris = {}
    
    # Upload application details (simulates loan origination database)
    app_key = f"applications/{application_id}.json"
    s3_client.put_object(
        Bucket=bucket_name,
        Key=app_key,
        Body=json.dumps(get_application_details(), indent=2),
        ContentType='application/json'
    )
    s3_uris['application'] = f"s3://{bucket_name}/{app_key}"
    
    # Upload BDA payslip results (simulates document processing system)
    payslip_key = f"bda-results/payslip-{application_id}.json"
    s3_client.put_object(
        Bucket=bucket_name,
        Key=payslip_key,
        Body=json.dumps(get_payslip_bda_result(), indent=2),
        ContentType='application/json'
    )
    s3_uris['payslip_bda'] = f"s3://{bucket_name}/{payslip_key}"
    
    # Upload bank data (simulates CDR/banking API)
    bank_key = f"bank-data/{application_id}.json"
    s3_client.put_object(
        Bucket=bucket_name,
        Key=bank_key,
        Body=json.dumps(get_bank_statement_bda_result(), indent=2),
        ContentType='application/json'
    )
    s3_uris['bank_data'] = f"s3://{bucket_name}/{bank_key}"
    
    # Upload credit report (simulates credit bureau API)
    credit_key = f"credit-reports/{application_id}.json"
    s3_client.put_object(
        Bucket=bucket_name,
        Key=credit_key,
        Body=json.dumps(get_credit_report_data(), indent=2),
        ContentType='application/json'
    )
    s3_uris['credit_report'] = f"s3://{bucket_name}/{credit_key}"
    
    print(f"Uploaded sample data for application {application_id}")
    return s3_uris


def get_application_details(application_id: str, bucket_name: str) -> Dict:
    """
    Retrieve loan application details from S3 (simulates loan origination DB).
    
    In production, this would query a loan origination database or API.
    For the workshop, we retrieve from S3 to demonstrate the pattern.
    
    Args:
        application_id: Unique application identifier
        bucket_name: S3 bucket name
        
    Returns:
        Dict: Application details
    """
    s3_client = boto3.client('s3')
    
    try:
        key = f"applications/{application_id}.json"
        response = s3_client.get_object(Bucket=bucket_name, Key=key)
        content = response['Body'].read().decode('utf-8')
        return json.loads(content)
    except ClientError as e:
        if e.response['Error']['Code'] == 'NoSuchKey':
            raise FileNotFoundError(f"Application not found: {application_id}")
        else:
            raise Exception(f"S3 access error: {e}")


def get_document_from_s3(s3_uri: str) -> Dict:
    """
    Retrieve BDA processed document from S3.
    
    In production, this might come from a document processing service API
    or a document storage system. For the workshop, we use S3.
    
    Args:
        s3_uri: S3 URI of the document
        
    Returns:
        Dict: Document content
    """
    s3_client = boto3.client('s3')
    
    try:
        # Parse S3 URI
        if not s3_uri.startswith('s3://'):
            raise ValueError(f"Invalid S3 URI format: {s3_uri}")
        
        parts = s3_uri[5:].split('/', 1)
        bucket_name = parts[0]
        key = parts[1]
        
        response = s3_client.get_object(Bucket=bucket_name, Key=key)
        content = response['Body'].read().decode('utf-8')
        return json.loads(content)
        
    except ClientError as e:
        if e.response['Error']['Code'] == 'NoSuchKey':
            raise FileNotFoundError(f"Document not found: {s3_uri}")
        else:
            raise Exception(f"S3 access error: {e}")
    except json.JSONDecodeError:
        raise ValueError(f"Invalid JSON in S3 document: {s3_uri}")


def get_bank_account_details(application_id: str, bucket_name: str) -> Dict:
    """
    Retrieve bank transaction data from S3 (simulates CDR API).
    
    In production, this would call Consumer Data Right (CDR) APIs or
    banking APIs to get real-time account and transaction data.
    
    Args:
        application_id: Unique application identifier
        bucket_name: S3 bucket name
        
    Returns:
        Dict: Bank account and transaction data
    """
    s3_client = boto3.client('s3')
    
    try:
        key = f"bank-data/{application_id}.json"
        response = s3_client.get_object(Bucket=bucket_name, Key=key)
        content = response['Body'].read().decode('utf-8')
        return json.loads(content)
    except ClientError as e:
        if e.response['Error']['Code'] == 'NoSuchKey':
            raise FileNotFoundError(f"Bank data not found: {application_id}")
        else:
            raise Exception(f"S3 access error: {e}")


def get_credit_report(application_id: str, bucket_name: str) -> Dict:
    """
    Retrieve credit report from S3 (simulates credit bureau API).
    
    In production, this would call credit bureau APIs (Equifax, Experian, etc.)
    to get real-time credit reports and scores.
    
    Args:
        application_id: Unique application identifier
        bucket_name: S3 bucket name
        
    Returns:
        Dict: Credit report data
    """
    s3_client = boto3.client('s3')
    
    try:
        key = f"credit-reports/{application_id}.json"
        response = s3_client.get_object(Bucket=bucket_name, Key=key)
        content = response['Body'].read().decode('utf-8')
        return json.loads(content)
    except ClientError as e:
        if e.response['Error']['Code'] == 'NoSuchKey':
            raise FileNotFoundError(f"Credit report not found: {application_id}")
        else:
            raise Exception(f"S3 access error: {e}")


def cleanup_workshop_resources(bucket_name: str) -> None:
    """
    Clean up S3 resources after workshop.
    
    Args:
        bucket_name: S3 bucket name to clean up
    """
    s3_client = boto3.client('s3')
    
    try:
        # Delete all objects in bucket
        response = s3_client.list_objects_v2(Bucket=bucket_name)
        
        if 'Contents' in response:
            objects = [{'Key': obj['Key']} for obj in response['Contents']]
            s3_client.delete_objects(
                Bucket=bucket_name,
                Delete={'Objects': objects}
            )
        
        # Delete bucket
        s3_client.delete_bucket(Bucket=bucket_name)
        print(f"Cleaned up S3 bucket: {bucket_name}")
        
    except ClientError as e:
        print(f"Warning: Could not clean up bucket {bucket_name}: {e}")