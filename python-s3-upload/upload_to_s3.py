#!/usr/bin/env python3
"""
upload_to_s3.py – Upload files (including large ones) to Amazon S3.

Features:
  - Multipart upload for files > 100 MB
  - Retry with exponential backoff
  - Logging to upload.log
  - Presigned URL generation (optional)
  - YAML/JSON config file support (optional)
  - Recursive folder upload (optional)
"""

import argparse
import json
import logging
import os
import sys
import time
from datetime import datetime

import boto3
from boto3.s3.transfer import TransferConfig
from botocore.exceptions import BotoCoreError, ClientError

# ──────────────────────────────────────────────
# Constants
# ──────────────────────────────────────────────
MULTIPART_THRESHOLD = 100 * 1024 * 1024  # 100 MB
MULTIPART_CHUNKSIZE = 25 * 1024 * 1024   # 25 MB
MAX_RETRIES = 3
PRESIGNED_URL_EXPIRY = 3600              # 1 hour

# ──────────────────────────────────────────────
# Logger Setup
# ──────────────────────────────────────────────
logger = logging.getLogger("s3_uploader")
logger.setLevel(logging.INFO)

# File handler
fh = logging.FileHandler("upload.log")
fh.setLevel(logging.INFO)
fh.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-7s | %(message)s"))
logger.addHandler(fh)

# Console handler
ch = logging.StreamHandler()
ch.setLevel(logging.INFO)
ch.setFormatter(logging.Formatter("%(asctime)s | %(levelname)-7s | %(message)s"))
logger.addHandler(ch)


# ──────────────────────────────────────────────
# Helpers
# ──────────────────────────────────────────────
def human_size(num_bytes: int) -> str:
    """Return a human-readable file size string."""
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if abs(num_bytes) < 1024:
            return f"{num_bytes:.2f} {unit}"
        num_bytes /= 1024
    return f"{num_bytes:.2f} PB"


def get_s3_client(profile: str | None = None):
    """Create and return a boto3 S3 client."""
    session = boto3.Session(profile_name=profile) if profile else boto3.Session()
    return session.client("s3")


def upload_file(
    s3_client,
    file_path: str,
    bucket: str,
    key: str,
    generate_presigned: bool = False,
) -> bool:
    """
    Upload a single file to S3 with retry logic.
    Uses multipart upload automatically for files > 100 MB.
    Returns True on success, False on failure.
    """
    file_size = os.path.getsize(file_path)
    upload_type = "multipart" if file_size > MULTIPART_THRESHOLD else "standard"

    transfer_config = TransferConfig(
        multipart_threshold=MULTIPART_THRESHOLD,
        multipart_chunksize=MULTIPART_CHUNKSIZE,
        max_concurrency=10,
        use_threads=True,
    )

    logger.info(
        "Uploading: %s (%s) → s3://%s/%s [%s]",
        file_path,
        human_size(file_size),
        bucket,
        key,
        upload_type,
    )

    for attempt in range(1, MAX_RETRIES + 1):
        try:
            s3_client.upload_file(
                file_path,
                bucket,
                key,
                Config=transfer_config,
            )
            logger.info(
                "SUCCESS | File: %s | Size: %s | Bucket: %s | Key: %s",
                file_path,
                human_size(file_size),
                bucket,
                key,
            )

            # Generate presigned URL if requested
            if generate_presigned:
                try:
                    url = s3_client.generate_presigned_url(
                        "get_object",
                        Params={"Bucket": bucket, "Key": key},
                        ExpiresIn=PRESIGNED_URL_EXPIRY,
                    )
                    logger.info("Presigned URL (expires in %ds): %s", PRESIGNED_URL_EXPIRY, url)
                except ClientError as e:
                    logger.warning("Could not generate presigned URL: %s", e)

            return True

        except (BotoCoreError, ClientError) as e:
            wait = 2 ** attempt
            logger.warning(
                "Attempt %d/%d failed for %s: %s – retrying in %ds",
                attempt,
                MAX_RETRIES,
                file_path,
                e,
                wait,
            )
            time.sleep(wait)

    logger.error("FAILED | File: %s | Exhausted %d retries", file_path, MAX_RETRIES)
    return False


def upload_directory(
    s3_client,
    directory: str,
    bucket: str,
    prefix: str,
    generate_presigned: bool = False,
) -> tuple[int, int]:
    """
    Recursively upload all files in a directory.
    Returns (success_count, failure_count).
    """
    success, failure = 0, 0
    for root, _dirs, files in os.walk(directory):
        for filename in files:
            file_path = os.path.join(root, filename)
            relative = os.path.relpath(file_path, directory)
            key = os.path.join(prefix, relative).replace("\\", "/")
            if upload_file(s3_client, file_path, bucket, key, generate_presigned):
                success += 1
            else:
                failure += 1
    return success, failure


def load_config(config_path: str) -> dict:
    """Load configuration from a YAML or JSON file."""
    ext = os.path.splitext(config_path)[1].lower()
    with open(config_path, "r") as f:
        if ext in (".yaml", ".yml"):
            try:
                import yaml
            except ImportError:
                logger.error("PyYAML is required to read YAML configs. Install it with: pip install pyyaml")
                sys.exit(1)
            return yaml.safe_load(f)
        elif ext == ".json":
            return json.load(f)
        else:
            logger.error("Unsupported config format: %s (use .yaml, .yml, or .json)", ext)
            sys.exit(1)


# ──────────────────────────────────────────────
# CLI
# ──────────────────────────────────────────────
def parse_args():
    parser = argparse.ArgumentParser(
        description="Upload files to Amazon S3 with multipart support for large files.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Upload a single file
  python upload_to_s3.py --file backup.tar.gz --bucket my-bucket

  # Upload with a custom key prefix
  python upload_to_s3.py --file data.csv --bucket my-bucket --key backups/data.csv

  # Upload and get a presigned URL
  python upload_to_s3.py --file report.pdf --bucket my-bucket --presigned-url

  # Recursively upload a folder
  python upload_to_s3.py --file ./logs/ --bucket my-bucket --key logs/ --recursive

  # Use a YAML config file
  python upload_to_s3.py --config config.yaml
        """,
    )
    parser.add_argument("--file", help="Path to the file or directory to upload")
    parser.add_argument("--bucket", help="Target S3 bucket name")
    parser.add_argument("--key", help="Destination key/prefix in S3 (default: filename)")
    parser.add_argument("--profile", help="AWS CLI profile name")
    parser.add_argument("--presigned-url", action="store_true", help="Generate a presigned URL after upload")
    parser.add_argument("--config", help="Path to a YAML or JSON config file")
    parser.add_argument("--recursive", action="store_true", help="Recursively upload all files in a directory")
    return parser.parse_args()


def main():
    args = parse_args()

    # Merge config file values with CLI arguments (CLI takes precedence)
    config = {}
    if args.config:
        config = load_config(args.config)

    file_path = args.file or config.get("file")
    bucket = args.bucket or config.get("bucket")
    key = args.key or config.get("key")
    profile = args.profile or config.get("profile")
    presigned = args.presigned_url or config.get("presigned_url", False)
    recursive = args.recursive or config.get("recursive", False)

    if not file_path or not bucket:
        logger.error("Both --file and --bucket are required (via CLI or config).")
        sys.exit(1)

    if not os.path.exists(file_path):
        logger.error("Path does not exist: %s", file_path)
        sys.exit(1)

    s3_client = get_s3_client(profile)

    start_time = time.time()

    if os.path.isdir(file_path):
        if not recursive:
            logger.error("%s is a directory. Use --recursive to upload all files.", file_path)
            sys.exit(1)
        prefix = key or os.path.basename(os.path.normpath(file_path))
        success, failure = upload_directory(s3_client, file_path, bucket, prefix, presigned)
        elapsed = time.time() - start_time
        logger.info(
            "Directory upload complete: %d succeeded, %d failed (%.1fs elapsed)",
            success,
            failure,
            elapsed,
        )
        sys.exit(1 if failure > 0 else 0)
    else:
        destination_key = key or os.path.basename(file_path)
        ok = upload_file(s3_client, file_path, bucket, destination_key, presigned)
        elapsed = time.time() - start_time
        logger.info("Completed in %.1fs", elapsed)
        sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
