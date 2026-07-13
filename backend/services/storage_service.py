import os
from abc import ABC, abstractmethod
from core.config import settings
from utils.logger import logger
from utils.file_helpers import sanitize_filename

class StorageService(ABC):
    @abstractmethod
    def save_file(self, file_content: bytes, filename: str, folder: str = "") -> str:
        """
        Saves a file and returns its path or URI identifier.
        """
        pass

    @abstractmethod
    def delete_file(self, file_path: str) -> bool:
        """
        Deletes a file from storage. Returns True if successful.
        """
        pass

class LocalStorageService(StorageService):
    def __init__(self, base_dir: str = settings.UPLOAD_DIR):
        self.base_dir = base_dir
        os.makedirs(self.base_dir, exist_ok=True)

    def save_file(self, file_content: bytes, filename: str, folder: str = "") -> str:
        target_dir = os.path.join(self.base_dir, folder) if folder else self.base_dir
        os.makedirs(target_dir, exist_ok=True)
        
        safe_name = sanitize_filename(filename)
        dest_path = os.path.join(target_dir, safe_name)
        
        try:
            with open(dest_path, "wb") as buffer:
                buffer.write(file_content)
            logger.info(f"File saved successfully locally at: {dest_path}")
            # Normalize path slashes for cross platform consistency
            return dest_path.replace("\\", "/")
        except Exception as e:
            logger.error(f"Failed to write file to local disk: {e}")
            raise IOError(f"Could not save file locally: {e}")

    def delete_file(self, file_path: str) -> bool:
        try:
            # Re-normalize path
            normalized_path = file_path.replace("/", os.sep).replace("\\", os.sep)
            if os.path.exists(normalized_path):
                os.remove(normalized_path)
                logger.info(f"File deleted successfully from: {normalized_path}")
                return True
            else:
                logger.warning(f"File not found for deletion: {normalized_path}")
                return False
        except Exception as e:
            logger.error(f"Failed to delete file from disk: {e}")
            return False

# Dependency injection provider for storage service
def get_storage_service() -> StorageService:
    return LocalStorageService()
