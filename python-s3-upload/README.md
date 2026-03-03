# Task 4 – Python S3 Upload Script

A Python CLI tool to upload files (including large ones > 100 MB) to Amazon S3 using multipart upload, with retry logic and logging.

## Features

- ✅ Multipart upload for files > 100 MB
- ✅ Retry with exponential backoff (3 attempts)
- ✅ Logging to `upload.log` (file name, size, status, timestamp)
- ✅ CLI arguments: `--file`, `--bucket`, `--key`, `--profile`
- ✅ **Bonus:** Presigned URL generation (`--presigned-url`)
- ✅ **Bonus:** YAML/JSON config file support (`--config`)
- ✅ **Bonus:** Recursive folder upload (`--recursive`)

## Prerequisites

- Python 3.10+
- AWS CLI configured (`aws configure`) or IAM credentials available
- An existing S3 bucket

## Installation

```bash
cd python-s3-upload
pip install -r requirements.txt
```

## Usage

```bash
# Upload a single file
python upload_to_s3.py --file backup.tar.gz --bucket my-bucket

# Upload with a custom S3 key
python upload_to_s3.py --file data.csv --bucket my-bucket --key backups/data.csv

# Upload and get a presigned URL for sharing
python upload_to_s3.py --file report.pdf --bucket my-bucket --presigned-url

# Upload using a specific AWS profile
python upload_to_s3.py --file data.csv --bucket my-bucket --profile production

# Recursively upload all files in a folder
python upload_to_s3.py --file ./logs/ --bucket my-bucket --key logs/ --recursive

# Use a config file for repeated uploads
python upload_to_s3.py --config config.yaml
```

## Config File (YAML)

```yaml
file: "./data/backup.tar.gz"
bucket: "my-s3-bucket"
key: "backups/2026/backup.tar.gz"
profile: "default"
presigned_url: true
recursive: false
```

## Sample Log Output

```
2026-02-27 19:30:01 | INFO    | Uploading: ./data/report.pdf (2.45 MB) → s3://my-bucket/reports/report.pdf [standard]
2026-02-27 19:30:03 | INFO    | SUCCESS | File: ./data/report.pdf | Size: 2.45 MB | Bucket: my-bucket | Key: reports/report.pdf
2026-02-27 19:30:03 | INFO    | Presigned URL (expires in 3600s): https://my-bucket.s3.amazonaws.com/...
2026-02-27 19:31:10 | INFO    | Uploading: ./data/db-backup.sql.gz (250.00 MB) → s3://my-bucket/backups/db-backup.sql.gz [multipart]
2026-02-27 19:33:45 | INFO    | SUCCESS | File: ./data/db-backup.sql.gz | Size: 250.00 MB | Bucket: my-bucket | Key: backups/db-backup.sql.gz
```

## File Structure

```
python-s3-upload/
├── upload_to_s3.py     # Main script
├── requirements.txt    # Python dependencies
├── config.yaml         # Example config file
├── upload.log          # Sample log output
└── README.md
```
