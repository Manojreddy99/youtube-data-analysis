import os
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '..', 'infra', '.env'))

class Settings:
    AWS_REGION = os.getenv('AWS_REGION')
    S3_BUCKET = os.getenv('S3_BUCKET')
    PG_HOST = os.getenv('PG_HOST')
    PG_PORT = int(os.getenv('PG_PORT', '5432'))
    PG_DB = os.getenv('PG_DB')
    PG_USER = os.getenv('PG_USER')
    PG_PASSWORD = os.getenv('PG_PASSWORD')

    @staticmethod
    def pg_url():
        return f"postgresql+psycopg2://{Settings.PG_USER}:{Settings.PG_PASSWORD}@{Settings.PG_HOST}:{Settings.PG_PORT}/{Settings.PG_DB}"