import os
from pathlib import Path
import boto3
from botocore.exceptions import NoCredentialsError
from dotenv import load_dotenv
from typing import Optional
import io

load_dotenv()

LOCAL_STORAGE_PATH = Path("uploads")

AWS_BUCKET = os.getenv("AWS_BUCKET", "ai-portraits-uploads")

S3_CLIENT = None
access_key = os.getenv("AWS_ACCESS_KEY_ID")
secret_key = os.getenv("AWS_SECRET_ACCESS_KEY")
region = os.getenv("AWS_REGION", "us-east-1")
if access_key and secret_key:
    S3_CLIENT = boto3.client(
        "s3",
        aws_access_key_id=access_key,
        aws_secret_access_key=secret_key,
        region_name=region,
    )

def init_storage():
    LOCAL_STORAGE_PATH.mkdir(exist_ok=True)

def upload_file(file_bytes: bytes, job_id: str, asset_type: str, is_local: bool = True) -> str:
    if is_local:
        path = LOCAL_STORAGE_PATH / job_id / f"{asset_type}.jpg"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(file_bytes)
        return f"./{path}"
    else:
        if S3_CLIENT is None:
            raise NoCredentialsError("No AWS credentials found")
        key = f"{job_id}/{asset_type}.jpg"
        S3_CLIENT.upload_fileobj(io.BytesIO(file_bytes), AWS_BUCKET, key)
        return f"s3://{AWS_BUCKET}/{key}"

def download_file(storage_path: str) -> Optional[bytes]:
    if storage_path.startswith("./uploads"):
        return Path(storage_path).read_bytes()
    if storage_path.startswith("s3://"):
        if S3_CLIENT is None:
            return None
        # Parse bucket/key
        uri = storage_path[5:]  # remove s3://
        bucket, key = uri.split("/", 1)
        response = S3_CLIENT.get_object(Bucket=bucket, Key=key)
        return response["Body"].read()
    return None

def delete_file(storage_path: str):
    if storage_path.startswith("./uploads"):
        Path(storage_path).unlink(missing_ok=True)
    elif storage_path.startswith("s3://"):
        if S3_CLIENT:
            uri = storage_path[5:]
            bucket, key = uri.split("/", 1)
            S3_CLIENT.delete_object(Bucket=bucket, Key=key)

def is_s3_mode() -> bool:
    return S3_CLIENT is not None