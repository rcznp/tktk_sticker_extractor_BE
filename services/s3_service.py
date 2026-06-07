import os
import boto3

from pathlib import Path
from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")


# ==========================================================
# S3 CLIENT
# ==========================================================

s3 = boto3.client(
    "s3",
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY"),
    region_name=os.getenv("AWS_REGION")
)

BUCKET = os.getenv("S3_BUCKET")


# ==========================================================
# BUILD PUBLIC URL
# ==========================================================

def build_s3_url(s3_key):

    return (
        f"https://{BUCKET}.s3.amazonaws.com/{s3_key}"
    )


# ==========================================================
# UPLOAD FILE
# ==========================================================

def upload_file(local_path, s3_key):

    s3.upload_file(
        local_path,
        BUCKET,
        s3_key
    )

    return build_s3_url(s3_key)


# ==========================================================
# UPLOAD STICKER
# ==========================================================

def upload_sticker(
    s3_key,
    local_path
):

    s3.upload_file(
        local_path,
        BUCKET,
        s3_key
    )

    return build_s3_url(s3_key)