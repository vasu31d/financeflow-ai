import os
import re
import uuid
from typing import Optional, Set

ALLOWED_EXTENSIONS: Set[str] = {"pdf", "png", "jpg", "jpeg", "csv"}

def get_file_extension(filename: Optional[str]) -> str:
    if not filename:
        return ""
    if "." not in filename:
        return ""
    return filename.rsplit(".", 1)[1].lower()

def is_allowed_file(filename: Optional[str]) -> bool:
    ext = get_file_extension(filename)
    return ext in ALLOWED_EXTENSIONS

def sanitize_filename(filename: str) -> str:
    """
    Sanitizes the filename to prevent directory traversal and appends a unique UUID
    to avoid file collisions.
    """
    # Extract extension
    ext = get_file_extension(filename)
    
    # Strip directory path and keep basename
    base = os.path.basename(filename)
    if "." in base:
        base = base.rsplit(".", 1)[0]
        
    # Replace non-alphanumeric/underscore/hyphen characters with underscores
    safe_base = re.sub(r"[^\w\-_]", "_", base)
    
    # Generate unique suffix
    unique_id = uuid.uuid4().hex
    
    return f"{safe_base}_{unique_id}.{ext}" if ext else f"{safe_base}_{unique_id}"
