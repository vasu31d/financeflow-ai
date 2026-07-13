import os
import pytest
from utils.file_helpers import is_allowed_file, sanitize_filename
from services.storage_service import LocalStorageService

def test_allowed_files():
    assert is_allowed_file("invoice.pdf") is True
    assert is_allowed_file("receipt.png") is True
    assert is_allowed_file("statement.csv") is True
    assert is_allowed_file("photo.jpg") is True
    assert is_allowed_file("photo.jpeg") is True
    assert is_allowed_file("malicious.exe") is False
    assert is_allowed_file("no_extension") is False

def test_sanitize_filename():
    filename = "../../secret_invoice.pdf"
    sanitized = sanitize_filename(filename)
    assert ".." not in sanitized
    assert "/" not in sanitized
    assert "\\" not in sanitized
    assert sanitized.endswith(".pdf")
    
    # Check that it contains a unique ID (uuid hex string is 32 chars)
    # the sanitized name format is: safe_base_{unique_id}.pdf
    name_parts = sanitized.rsplit(".", 1)[0].split("_")
    assert len(name_parts[-1]) == 32

def test_local_storage_lifecycle():
    storage = LocalStorageService(base_dir="./test_uploads")
    
    test_content = b"hello financeflow"
    filename = "test_invoice.pdf"
    
    # Save file
    saved_path = storage.save_file(test_content, filename, folder="invoices")
    
    assert os.path.exists(saved_path)
    with open(saved_path, "rb") as f:
        assert f.read() == test_content
        
    # Delete file
    delete_result = storage.delete_file(saved_path)
    assert delete_result is True
    assert not os.path.exists(saved_path)
    
    # Clean up test_uploads directory
    if os.path.exists("./test_uploads/invoices"):
        os.rmdir("./test_uploads/invoices")
    if os.path.exists("./test_uploads"):
        os.rmdir("./test_uploads")
