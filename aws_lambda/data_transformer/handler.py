"""
AWS Lambda: Data Transformer
==============================
This Lambda function transforms data between formats (JSON ↔ CSV, etc.)

BEGINNER EXPLANATION:
    This Lambda is invoked (called) by the Storage Service when someone
    wants to convert data from one format to another.
    
    Examples:
    - Convert a CSV file to JSON
    - Transform JSON data structure
    - Aggregate data from multiple JSON files
    - Generate reports from raw data

TRIGGER: Direct invocation from Storage Service (not S3 events)

USE CASE:
    1. User uploads a CSV file
    2. Storage Service stores it in S3
    3. User requests: "Convert this CSV to JSON"
    4. Storage Service invokes this Lambda
    5. Lambda reads CSV, converts to JSON, stores result in S3
    6. Lambda returns the location of the converted file
"""

import json
import csv
import io
import os
from datetime import datetime

import boto3


s3_client = boto3.client("s3")

FILE_BUCKET = os.environ.get("S3_BUCKET_NAME", "cloud-library-storage")
JSON_BUCKET = os.environ.get("S3_JSON_BUCKET_NAME", "cloud-library-json-data")


def handler(event, context):
    """
    Lambda handler for data transformation.
    
    EVENT STRUCTURE (from direct invocation):
    {
        "action": "csv_to_json" | "json_transform" | "aggregate",
        "source_bucket": "bucket-name",
        "source_key": "path/to/file.csv",
        "output_key": "path/to/output.json",
        "options": {
            "delimiter": ",",
            "headers": true
        }
    }
    """
    print(f"Data Transformer triggered: {json.dumps(event, indent=2)}")
    
    action = event.get("action", "")
    source_bucket = event.get("source_bucket", FILE_BUCKET)
    source_key = event.get("source_key", "")
    output_key = event.get("output_key", "")
    options = event.get("options", {})
    
    try:
        if action == "csv_to_json":
            result = csv_to_json(source_bucket, source_key, output_key, options)
        elif action == "json_transform":
            result = transform_json(source_bucket, source_key, output_key, options)
        elif action == "aggregate":
            result = aggregate_json(event.get("source_keys", []), output_key)
        else:
            return {
                "statusCode": 400,
                "body": {"error": f"Unknown action: {action}"},
            }
        
        return {
            "statusCode": 200,
            "body": {
                "message": f"Transformation '{action}' completed successfully",
                "result": result,
                "timestamp": datetime.utcnow().isoformat(),
            },
        }
    
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            "statusCode": 500,
            "body": {"error": str(e)},
        }


def csv_to_json(source_bucket: str, source_key: str, output_key: str, options: dict) -> dict:
    """
    Convert a CSV file in S3 to JSON.
    
    Steps:
    1. Download CSV from S3
    2. Parse CSV rows
    3. Convert to list of dictionaries
    4. Store as JSON in S3
    """
    # Download CSV
    response = s3_client.get_object(Bucket=source_bucket, Key=source_key)
    csv_content = response["Body"].read().decode("utf-8")
    
    # Parse CSV
    delimiter = options.get("delimiter", ",")
    reader = csv.DictReader(io.StringIO(csv_content), delimiter=delimiter)
    
    records = [row for row in reader]
    
    # Store as JSON
    json_data = {
        "source_file": source_key,
        "total_records": len(records),
        "converted_at": datetime.utcnow().isoformat(),
        "records": records,
    }
    
    if not output_key:
        output_key = source_key.rsplit(".", 1)[0] + ".json"
    
    s3_client.put_object(
        Bucket=JSON_BUCKET,
        Key=output_key,
        Body=json.dumps(json_data, indent=2),
        ContentType="application/json",
    )
    
    return {
        "records_converted": len(records),
        "output_bucket": JSON_BUCKET,
        "output_key": output_key,
    }


def transform_json(source_bucket: str, source_key: str, output_key: str, options: dict) -> dict:
    """
    Transform JSON data structure.
    
    Supports:
    - Flattening nested objects
    - Filtering fields
    - Renaming keys
    """
    # Download JSON
    response = s3_client.get_object(Bucket=source_bucket, Key=source_key)
    json_content = json.loads(response["Body"].read().decode("utf-8"))
    
    # Apply transformations
    fields_to_keep = options.get("fields", None)
    rename_map = options.get("rename", {})
    
    if isinstance(json_content, list):
        transformed = []
        for item in json_content:
            new_item = {}
            for key, value in item.items():
                if fields_to_keep and key not in fields_to_keep:
                    continue
                new_key = rename_map.get(key, key)
                new_item[new_key] = value
            transformed.append(new_item)
    else:
        transformed = json_content
    
    # Store result
    if not output_key:
        output_key = f"transformed/{source_key}"
    
    s3_client.put_object(
        Bucket=JSON_BUCKET,
        Key=output_key,
        Body=json.dumps(transformed, indent=2),
        ContentType="application/json",
    )
    
    return {
        "output_bucket": JSON_BUCKET,
        "output_key": output_key,
    }


def aggregate_json(source_keys: list, output_key: str) -> dict:
    """
    Aggregate multiple JSON files into one.
    
    Reads multiple JSON files from S3 and merges them into a single document.
    """
    aggregated_data = []
    
    for key in source_keys:
        try:
            response = s3_client.get_object(Bucket=JSON_BUCKET, Key=f"{key}.json")
            data = json.loads(response["Body"].read().decode("utf-8"))
            aggregated_data.append({"source": key, "data": data})
        except Exception as e:
            aggregated_data.append({"source": key, "error": str(e)})
    
    result = {
        "aggregated_at": datetime.utcnow().isoformat(),
        "total_sources": len(source_keys),
        "successful": len([d for d in aggregated_data if "error" not in d]),
        "documents": aggregated_data,
    }
    
    if not output_key:
        output_key = f"aggregated/{datetime.utcnow().strftime('%Y%m%d_%H%M%S')}.json"
    
    s3_client.put_object(
        Bucket=JSON_BUCKET,
        Key=output_key,
        Body=json.dumps(result, indent=2, default=str),
        ContentType="application/json",
    )
    
    return {
        "output_bucket": JSON_BUCKET,
        "output_key": output_key,
        "documents_processed": len(aggregated_data),
    }


# ══════════════════════════════════════════════════════════════════════════════
# LOCAL TESTING
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    test_event = {
        "action": "csv_to_json",
        "source_bucket": "cloud-library-storage",
        "source_key": "uploads/sample_data.csv",
        "output_key": "converted/sample_data.json",
        "options": {"delimiter": ","},
    }
    
    class MockContext:
        function_name = "data-transformer-local"
        memory_limit_in_mb = 256
        aws_request_id = "local-test-456"
    
    result = handler(test_event, MockContext())
    print(json.dumps(result, indent=2))
