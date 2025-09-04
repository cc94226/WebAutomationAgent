import logging
import os
import traceback

from azure.storage.blob import BlobServiceClient
from dotenv import load_dotenv

logger = logging.getLogger(__name__)
load_dotenv()


AZURE_STORAGE_ACCOUNT_CONNECTION_STRING = os.getenv("AZURE_STORAGE_ACCOUNT_CONNECTION_STRING")
AZURE_STORAGE_CONTAINER_NAME = os.getenv("AZURE_STORAGE_CONTAINER_NAME")
LOG_DIR = './logging'
SCREENSHOT_DIR = './screenshots'

# def upload_to_blob_storage(local_file_path, session_id, file_name, filetype):
#     try:
#         logger.info(f"Uploading file {file_name} to Azure Blob Storage")

#         storage_name,storage_key = extract_blob_info_from_connection_string(
#             AZURE_STORAGE_ACCOUNT_CONNECTION_STRING
#             )

#         # Upload File
#         blob_name = f'cf-guidewire-web-test-automation/{session_id}/{filetype}/{file_name}'
#         blob_name_folder = f'cf-guidewire-web-test-automation/{session_id}/{filetype}'

#         container_name = AZURE_STORAGE_CONTAINER_NAME
#         upload_to_azure_storage(storage_name, storage_key, container_name, blob_name, local_file_path)

#         # full_blob_url = f"https://{storage_name}.blob.core.windows.net/{container_name}/{blob_name}"
#         full_blob_url_folder = f"https://{storage_name}.blob.core.windows.net/{container_name}/{blob_name_folder}"

#         logger.info(f'File {file_name} uploaded successfully to Azure Blob Storage. URL: {full_blob_url_folder}')
#         return full_blob_url_folder
#     except Exception as e:
#         logger.exception(f"Error uploading file {file_name} to Azure Blob Storage: {str(e)}")
#         with open("./logging/err_logging.txt", "a") as f:
#             f.write("".join(traceback.TracebackException.from_exception(e).format()))        
#         raise e

# def upload_to_azure_storage(
#     storage_name, storage_key, container_name, blob_name, local_file_path
# ):
#     """
#     Uploads a local file to Azure Storage as a blob.

#     Args:
#         storage_name (str): The name of the Azure Storage account.
#         storage_key (str): The access key for the Azure Storage account.
#         container_name (str): The name of the container where the blob will be uploaded.
#         blob_name (str): The name of the blob to be created.
#         local_file_path (str): The local file path of the file to upload.

#     Returns:
#         None
#     """
#     # Create a BlobServiceClient object
#     blob_service_client = BlobServiceClient(
#         account_url=f"https://{storage_name}.blob.core.windows.net",
#         credential=storage_key,
#     )

#     # Get a reference to the container
#     container_client = blob_service_client.get_container_client(container_name)

#     # Upload the local file to Azure Storage
#     with open(local_file_path, "rb") as file:
#         blob_client = container_client.get_blob_client(blob_name)
#         blob_client.upload_blob(file)

#     print(
#         f"Local file '{local_file_path}' uploaded to blob '{blob_name}' successfully."
#     )

# def extract_blob_info_from_connection_string(connection_string):
#     """
#     Extracts storage_name and storage_key from an Azure Storage connection string.

#     Args:
#         connection_string (str): The connection string of the Azure Storage account.

#     Returns:
#         tuple: A tuple containing storage_name, storage_key
#     """
#     # Split the connection string into parts
#     parts = connection_string.split(";")
#     # Extract the storage_name, container_name, and blob_name
#     storage_name = None
#     storage_key = None
#     for part in parts:
#         if part.startswith("AccountName="):
#             storage_name = part.split("=")[1]
#         elif part.startswith("AccountKey="):
#             storage_key = part.split("AccountKey=")[1]
#     return storage_name, storage_key

# def blob_loop_logging_folder(session_id, log_dir = LOG_DIR):
#     print("====== Upload logging files into Blob ========")
#     local_directory = f'{log_dir}/{session_id}'
#     for filename in os.listdir(local_directory):
#         local_file_path = os.path.join(local_directory, filename)
#         logging_folder_url = upload_to_blob_storage(local_file_path, session_id, filename, 'logging')
#     return logging_folder_url

# def blob_loop_screenshots_folder(session_id, log_dir = SCREENSHOT_DIR):
#     print("====== Upload screenshot files into Blob ========")
#     local_directory = f'{log_dir}/{session_id}'
#     for filename in os.listdir(local_directory):
#         local_file_path = os.path.join(local_directory, filename)
#         screenshots_folder_url = upload_to_blob_storage(local_file_path, session_id, filename, 'screenshots')
#     return screenshots_folder_url
