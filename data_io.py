import os
from contextlib import closing

import boto3
import pandas as pd
from dotenv import load_dotenv


def load_listings():
    load_dotenv()
    client = boto3.client(
        "s3",
        endpoint_url=os.getenv("S3_ENDPOINT_URL", "https://storage.yandexcloud.net"),
        region_name=os.getenv("AWS_DEFAULT_REGION", "ru-central1"),
    )
    obj = client.get_object(
        Bucket=os.getenv("S3_BUCKET", "mlops26-course-bucket"),
        Key=os.getenv("S3_KEY", "prepared/train.csv"),
    )
    with closing(obj["Body"]) as body:
        return pd.read_csv(body)
