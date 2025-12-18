import boto3
from botocore.exceptions import ClientError
from app.core.config import settings
from typing import Optional
import uuid

class CDNService:
    def __init__(self):
        self.s3_client = boto3.client(
            's3',
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION
        )
        self.bucket_name = settings.S3_BUCKET_NAME
        self.base_url = settings.S3_BASE_URL
    
    def upload_file(self, file_content: bytes, file_name: str, content_type: str, folder: str = "") -> Optional[str]:
        """
        Upload file to S3 and return the URL
        """
        try:
            # Generate unique filename
            file_extension = file_name.split('.')[-1] if '.' in file_name else ''
            unique_filename = f"{uuid.uuid4()}.{file_extension}" if file_extension else str(uuid.uuid4())
            
            # Construct S3 key
            s3_key = f"{folder}/{unique_filename}" if folder else unique_filename
            
            # Upload to S3
            self.s3_client.put_object(
                Bucket=self.bucket_name,
                Key=s3_key,
                Body=file_content,
                ContentType=content_type,
                ACL='public-read'  # Make files publicly accessible
            )
            
            # Return public URL
            file_url = f"{self.base_url}/{s3_key}"
            return file_url
            
        except ClientError as e:
            print(f"Error uploading file to S3: {e}")
            return None
    
    def delete_file(self, file_url: str) -> bool:
        """
        Delete file from S3 using its URL
        """
        try:
            # Extract key from URL
            key = file_url.replace(f"{self.base_url}/", "")
            
            self.s3_client.delete_object(
                Bucket=self.bucket_name,
                Key=key
            )
            return True
        except ClientError as e:
            print(f"Error deleting file from S3: {e}")
            return False
    
    def generate_presigned_url(self, file_name: str, folder: str = "", expiration: int = 3600) -> Optional[str]:
        """
        Generate presigned URL for direct upload from client
        """
        try:
            file_extension = file_name.split('.')[-1] if '.' in file_name else ''
            unique_filename = f"{uuid.uuid4()}.{file_extension}" if file_extension else str(uuid.uuid4())
            s3_key = f"{folder}/{unique_filename}" if folder else unique_filename
            
            presigned_url = self.s3_client.generate_presigned_post(
                Bucket=self.bucket_name,
                Key=s3_key,
                Fields={'acl': 'public-read'},
                Conditions=[
                    {'acl': 'public-read'},
                    {'Content-Type': 'application/octet-stream'}
                ],
                ExpiresIn=expiration
            )
            
            return {
                "url": presigned_url["url"],
                "fields": presigned_url["fields"],
                "file_url": f"{self.base_url}/{s3_key}"
            }
        except ClientError as e:
            print(f"Error generating presigned URL: {e}")
            return None

cdn_service = CDNService()

