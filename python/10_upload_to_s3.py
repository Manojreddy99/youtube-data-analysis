import os, glob
import boto3
from datetime import datetime
from utils import Settings

s3 = boto3.client('s3', region_name=Settings.AWS_REGION)

LOCAL_RAW_DIR = os.path.join(os.path.dirname(__file__), '..', 'data_raw')
INGEST_DATE = datetime.utcnow().strftime('%Y/%m/%d')

for csv_path in glob.glob(os.path.join(LOCAL_RAW_DIR, '*.csv')):
    fname = os.path.basename(csv_path)
    key = f"raw/youtube/all/{INGEST_DATE}/{fname}"
    print(f"Uploading {fname} -> s3://{Settings.S3_BUCKET}/{key}")
    s3.upload_file(csv_path, Settings.S3_BUCKET, key)