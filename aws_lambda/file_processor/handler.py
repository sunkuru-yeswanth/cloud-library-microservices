"""
AWS Lambda: File Processor
===========================
This Lambda function processes files uploaded to S3.

BEGINNER EXPLANATION:
    AWS Lambda = Code that runs WITHOUT a server
    
    How it works:
    1. Someone uploads a file to S3
    2. S3 sends a notification to Lambda
    3. Lambda runs this code automatically
    4. The code processes the file (resize image, extract text, etc.)
    5. Lambda shuts down (you only pay for execution time)
    
    Benefits:
    - No server to manage
    - Scales automatically (100 uploads? 100 Lambda instances!)
    - Pay only when code runs (no idle costs)
    - Perfect for event-driven processing

TRIGGER: S3 PutObject event (when a file is uploaded)

WHAT THIS DOES:
    1. Receives the S3 event (file info)
    2. Downloads the file
    3. Extracts metadata (size, type, etc.)
    4. Stores metadata as JSON in the JSON bucket
    5. Returns processing result
"""

import json
import os
from datetime import datetime

import boto3


# Initialize AWS clients
s3_client = boto3.client("s3")

# Environment variables (set in Lambda configuration)
JSON_BUCKET = os.environ.get("S3_JSON_BUCKET_NAME", "cloud-library-json-data")


def handler(event, context):
    """
    Lambda handler function - entry point for the Lambda.
    
    Args:
        event: The S3 event that triggered this Lambda
               Contains: bucket name, file key, file size, etc.
        context: Lambda runtime info (function name, memory, time remaining)
    
    Returns:
        Dict with processing result
    
    EVENT STRUCTURE (from S3):
    {
        "Records": [{
            "s3": {
                "bucket": {"name": "my-bucket"},
                "object": {"key": "uploads/photo.jpg", "size": 12345}
            }
        }]
    }
    """
    print(f"Lambda triggered at {datetime.utcnow().isoformat()}")
    print(f"Event: {json.dumps(event, indent=2)}")
    
    results = []
    
    # Process each record (S3 can batch multiple events)
    for record in event.get("Records", []):
        s3_info = record.get("s3", {})
        bucket_name = s3_info.get("bucket", {}).get("name", "")
        object_key = s3_info.get("object", {}).get("key", "")
        object_size = s3_info.get("object", {}).get("size", 0)
        
        print(f"Processing: {bucket_name}/{object_key} ({object_size} bytes)")
        
        try:
            # Get file metadata from S3
            head_response = s3_client.head_object(
                Bucket=bucket_name,
                Key=object_key,
            )
            
            # Extract useful metadata
            file_metadata = {
                "file_key": object_key,
                "bucket": bucket_name,
                "size_bytes": object_size,
                "content_type": head_response.get("ContentType", "unknown"),
                "last_modified": head_response.get("LastModified", "").isoformat() 
                    if head_response.get("LastModified") else None,
                "custom_metadata": head_response.get("Metadata", {}),
                "processed_at": datetime.utcnow().isoformat(),
                "processing_details": {
                    "lambda_function": context.function_name if context else "local",
                    "memory_mb": context.memory_limit_in_mb if context else 0,
                    "request_id": context.aws_request_id if context else "local",
                },
            }
            
            # Determine file type and add type-specific metadata
            extension = object_key.rsplit(".", 1)[-1].lower() if "." in object_key else ""
            file_metadata["file_extension"] = extension
            file_metadata["file_category"] = categorize_file(extension)
            
            # Store metadata in JSON bucket
            metadata_key = f"metadata/{object_key.replace('/', '_')}_metadata.json"
            s3_client.put_object(
                Bucket=JSON_BUCKET,
                Key=metadata_key,
                Body=json.dumps(file_metadata, indent=2, default=str),
                ContentType="application/json",
            )
            
            results.append({
                "status": "success",
                "file": object_key,
                "metadata_stored_at": metadata_key,
            })
            
            print(f"Successfully processed: {object_key}")
            
        except Exception as e:
            error_msg = f"Error processing {object_key}: {str(e)}"
            print(error_msg)
            results.append({
                "status": "error",
                "file": object_key,
                "error": str(e),
            })
    
    response = {
        "statusCode": 200,
        "body": {
            "message": f"Processed {len(results)} file(s)",
            "results": results,
            "timestamp": datetime.utcnow().isoformat(),
        },
    }
    
    print(f"Lambda complete: {json.dumps(response, indent=2)}")
    return response


def categorize_file(extension: str) -> str:
    """Categorize a file by its extension."""
    categories = {
        "image": ["jpg", "jpeg", "png", "gif", "svg", "webp", "bmp"],
        "document": ["pdf", "doc", "docx", "txt", "rtf", "odt"],
        "spreadsheet": ["xls", "xlsx", "csv", "ods"],
        "archive": ["zip", "tar", "gz", "rar", "7z"],
        "code": ["py", "js", "ts", "java", "cpp", "go", "rs"],
        "data": ["json", "xml", "yaml", "yml", "toml"],
    }
    
    for category, extensions in categories.items():
        if extension in extensions:
            return category
    
    return "other"


# ══════════════════════════════════════════════════════════════════════════════
# LOCAL TESTING
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    """
    Test the Lambda locally with a simulated S3 event.
    Run: python handler.py
    """
    test_event = {
        "Records": [
            {
                "s3": {
                    "bucket": {"name": "cloud-library-storage"},
                    "object": {
                        "key": "uploads/test_document.pdf",
                        "size": 1024000,
                    },
                }
            }
        ]
    }
    
    # Mock context
    class MockContext:
        function_name = "file-processor-local"
        memory_limit_in_mb = 128
        aws_request_id = "local-test-123"
    
    result = handler(test_event, MockContext())
    print("\n\nFinal Result:")
    print(json.dumps(result, indent=2))
