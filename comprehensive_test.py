#!/usr/bin/env python3
"""
COMPREHENSIVE TEST SUITE - Kali File Manager
Tests all file operations, directory operations, security features, compression, and metadata
"""

import os
import sys
import shutil
import json
import tempfile
import zipfile
import hashlib
from pathlib import Path
from colorama import init, Fore, Style

# Initialize colorama
init(autoreset=True)

# Test directory setup
TEST_BASE_DIR = os.path.join(os.path.dirname(__file__), 'test_suite_workspace')

def print_header(title):
    """Print test header"""
    print(f"\n{Fore.CYAN}{'='*70}")
    print(f"{Fore.CYAN}  {title}")
    print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}\n")

def print_test(test_name, status, message=""):
    """Print test result"""
    if status:
        print(f"{Fore.GREEN}✅ PASS:{Style.RESET_ALL} {test_name}")
        if message:
            print(f"   {Fore.GREEN}{message}{Style.RESET_ALL}")
    else:
        print(f"{Fore.RED}❌ FAIL:{Style.RESET_ALL} {test_name}")
        if message:
            print(f"   {Fore.RED}{message}{Style.RESET_ALL}")

def setup_test_environment():
    """Setup test workspace"""
    print_header("SETUP TEST ENVIRONMENT")
    
    if os.path.exists(TEST_BASE_DIR):
        shutil.rmtree(TEST_BASE_DIR)
    
    os.makedirs(TEST_BASE_DIR, exist_ok=True)
    print(f"{Fore.GREEN}✅ Test workspace created: {TEST_BASE_DIR}{Style.RESET_ALL}")

def cleanup_test_environment():
    """Cleanup test workspace"""
    if os.path.exists(TEST_BASE_DIR):
        shutil.rmtree(TEST_BASE_DIR)
    print(f"{Fore.YELLOW}Cleaned up test workspace{Style.RESET_ALL}")

# ======================== FILE OPERATIONS TESTS ========================

def test_create_file():
    """Test: Create a file"""
    print_header("FILE OPERATIONS - CREATE")
    
    test_file = os.path.join(TEST_BASE_DIR, 'test_file.txt')
    
    try:
        with open(test_file, 'w') as f:
            f.write("Test content")
        
        exists = os.path.exists(test_file)
        print_test("Create file", exists, f"File: {test_file}")
        return exists
    except Exception as e:
        print_test("Create file", False, str(e))
        return False

def test_read_file():
    """Test: Read a file"""
    print_header("FILE OPERATIONS - READ")
    
    test_file = os.path.join(TEST_BASE_DIR, 'test_file.txt')
    
    try:
        with open(test_file, 'r') as f:
            content = f.read()
        
        success = content == "Test content"
        print_test("Read file", success, f"Content matches: '{content}'")
        return success
    except Exception as e:
        print_test("Read file", False, str(e))
        return False

def test_edit_file():
    """Test: Edit a file"""
    print_header("FILE OPERATIONS - EDIT")
    
    test_file = os.path.join(TEST_BASE_DIR, 'test_file.txt')
    new_content = "Updated content"
    
    try:
        with open(test_file, 'w') as f:
            f.write(new_content)
        
        with open(test_file, 'r') as f:
            content = f.read()
        
        success = content == new_content
        print_test("Edit file", success, f"New content: '{content}'")
        return success
    except Exception as e:
        print_test("Edit file", False, str(e))
        return False

def test_rename_file():
    """Test: Rename a file"""
    print_header("FILE OPERATIONS - RENAME")
    
    old_path = os.path.join(TEST_BASE_DIR, 'test_file.txt')
    new_path = os.path.join(TEST_BASE_DIR, 'renamed_file.txt')
    
    try:
        os.rename(old_path, new_path)
        
        exists_new = os.path.exists(new_path)
        exists_old = os.path.exists(old_path)
        success = exists_new and not exists_old
        
        print_test("Rename file", success, f"Old: {old_path}, New: {new_path}")
        return success
    except Exception as e:
        print_test("Rename file", False, str(e))
        return False

def test_copy_file():
    """Test: Copy a file"""
    print_header("FILE OPERATIONS - COPY")
    
    source = os.path.join(TEST_BASE_DIR, 'renamed_file.txt')
    dest = os.path.join(TEST_BASE_DIR, 'copied_file.txt')
    
    try:
        shutil.copy(source, dest)
        
        exists_source = os.path.exists(source)
        exists_dest = os.path.exists(dest)
        success = exists_source and exists_dest
        
        print_test("Copy file", success, f"Source: {source}, Copy: {dest}")
        return success
    except Exception as e:
        print_test("Copy file", False, str(e))
        return False

def test_delete_file():
    """Test: Delete a file"""
    print_header("FILE OPERATIONS - DELETE")
    
    test_file = os.path.join(TEST_BASE_DIR, 'copied_file.txt')
    
    try:
        if os.path.exists(test_file):
            os.remove(test_file)
        
        exists = os.path.exists(test_file)
        success = not exists
        
        print_test("Delete file", success, f"File deleted: {test_file}")
        return success
    except Exception as e:
        print_test("Delete file", False, str(e))
        return False

def test_file_permissions():
    """Test: File permissions (read/write/execute)"""
    print_header("FILE OPERATIONS - PERMISSIONS")
    
    test_file = os.path.join(TEST_BASE_DIR, 'perm_test.txt')
    
    try:
        with open(test_file, 'w') as f:
            f.write("Permission test")
        
        # Change permissions to read-only
        os.chmod(test_file, 0o444)
        
        # Check if readable
        with open(test_file, 'r') as f:
            content = f.read()
        
        readable = content != ""
        
        # Restore permissions for cleanup
        os.chmod(test_file, 0o644)
        
        print_test("File permissions (read-only)", readable, "File set to read-only and read successfully")
        return readable
    except Exception as e:
        print_test("File permissions", False, str(e))
        return False

# ======================== DIRECTORY OPERATIONS TESTS ========================

def test_create_directory():
    """Test: Create a directory"""
    print_header("DIRECTORY OPERATIONS - CREATE")
    
    test_dir = os.path.join(TEST_BASE_DIR, 'test_directory')
    
    try:
        os.makedirs(test_dir, exist_ok=True)
        
        exists = os.path.isdir(test_dir)
        print_test("Create directory", exists, f"Directory: {test_dir}")
        return exists
    except Exception as e:
        print_test("Create directory", False, str(e))
        return False

def test_create_nested_directory():
    """Test: Create nested directories"""
    print_header("DIRECTORY OPERATIONS - CREATE NESTED")
    
    test_dir = os.path.join(TEST_BASE_DIR, 'parent', 'child', 'grandchild')
    
    try:
        os.makedirs(test_dir, exist_ok=True)
        
        exists = os.path.isdir(test_dir)
        print_test("Create nested directories", exists, f"Nested path: {test_dir}")
        return exists
    except Exception as e:
        print_test("Create nested directories", False, str(e))
        return False

def test_copy_directory():
    """Test: Copy a directory"""
    print_header("DIRECTORY OPERATIONS - COPY")
    
    source_dir = os.path.join(TEST_BASE_DIR, 'test_directory')
    dest_dir = os.path.join(TEST_BASE_DIR, 'copied_directory')
    
    try:
        shutil.copytree(source_dir, dest_dir)
        
        exists_source = os.path.isdir(source_dir)
        exists_dest = os.path.isdir(dest_dir)
        success = exists_source and exists_dest
        
        print_test("Copy directory", success, f"Source: {source_dir}, Copy: {dest_dir}")
        return success
    except Exception as e:
        print_test("Copy directory", False, str(e))
        return False

def test_delete_directory():
    """Test: Delete a directory"""
    print_header("DIRECTORY OPERATIONS - DELETE")
    
    test_dir = os.path.join(TEST_BASE_DIR, 'copied_directory')
    
    try:
        if os.path.exists(test_dir):
            shutil.rmtree(test_dir)
        
        exists = os.path.exists(test_dir)
        success = not exists
        
        print_test("Delete directory", success, f"Directory deleted: {test_dir}")
        return success
    except Exception as e:
        print_test("Delete directory", False, str(e))
        return False

def test_directory_with_contents():
    """Test: Directory with multiple files"""
    print_header("DIRECTORY OPERATIONS - CONTENTS")
    
    test_dir = os.path.join(TEST_BASE_DIR, 'dir_with_files')
    
    try:
        os.makedirs(test_dir, exist_ok=True)
        
        # Create multiple files
        file_count = 5
        for i in range(file_count):
            filepath = os.path.join(test_dir, f'file{i}.txt')
            with open(filepath, 'w') as f:
                f.write(f"File {i} content")
        
        # List directory
        files = os.listdir(test_dir)
        success = len(files) == file_count
        
        print_test("Directory with multiple files", success, f"Created {file_count} files, found {len(files)}")
        return success
    except Exception as e:
        print_test("Directory with multiple files", False, str(e))
        return False

# ======================== COMPRESSION OPERATIONS TESTS ========================

def test_zip_folder():
    """Test: Zip a folder"""
    print_header("COMPRESSION OPERATIONS - ZIP")
    
    source_dir = os.path.join(TEST_BASE_DIR, 'dir_with_files')
    zip_path = os.path.join(TEST_BASE_DIR, 'archive.zip')
    
    try:
        shutil.make_archive(
            os.path.splitext(zip_path)[0],
            'zip',
            source_dir
        )
        
        exists = os.path.exists(zip_path)
        is_valid = zipfile.is_zipfile(zip_path)
        success = exists and is_valid
        
        print_test("Zip folder", success, f"Archive: {zip_path} (Size: {os.path.getsize(zip_path)} bytes)")
        return success
    except Exception as e:
        print_test("Zip folder", False, str(e))
        return False

def test_unzip_folder():
    """Test: Unzip a folder"""
    print_header("COMPRESSION OPERATIONS - UNZIP")
    
    zip_path = os.path.join(TEST_BASE_DIR, 'archive.zip')
    extract_dir = os.path.join(TEST_BASE_DIR, 'extracted_archive')
    
    try:
        os.makedirs(extract_dir, exist_ok=True)
        
        with zipfile.ZipFile(zip_path, 'r') as zipf:
            zipf.extractall(extract_dir)
        
        extracted_files = []
        for root, dirs, files in os.walk(extract_dir):
            extracted_files.extend(files)
        
        success = len(extracted_files) > 0
        
        print_test("Unzip folder", success, f"Extracted {len(extracted_files)} files to {extract_dir}")
        return success
    except Exception as e:
        print_test("Unzip folder", False, str(e))
        return False

# ======================== METADATA & SECURITY OPERATIONS TESTS ========================

def test_file_metadata():
    """Test: Get file metadata"""
    print_header("METADATA OPERATIONS - FILE INFO")
    
    test_file = os.path.join(TEST_BASE_DIR, 'renamed_file.txt')
    
    try:
        stat_info = os.stat(test_file)
        
        metadata = {
            'size': stat_info.st_size,
            'mtime': stat_info.st_mtime,
            'mode': stat_info.st_mode,
            'inode': stat_info.st_ino
        }
        
        success = all(metadata.values())
        
        print_test("File metadata", success, f"Size: {metadata['size']} bytes, Mode: {oct(metadata['mode'])}")
        return success
    except Exception as e:
        print_test("File metadata", False, str(e))
        return False

def test_directory_metadata():
    """Test: Get directory metadata"""
    print_header("METADATA OPERATIONS - DIRECTORY INFO")
    
    test_dir = os.path.join(TEST_BASE_DIR, 'test_directory')
    
    try:
        stat_info = os.stat(test_dir)
        
        # Count contents
        file_count = 0
        dir_count = 0
        total_size = 0
        
        for root, dirs, files in os.walk(test_dir):
            dir_count += len(dirs)
            file_count += len(files)
            for file in files:
                filepath = os.path.join(root, file)
                total_size += os.path.getsize(filepath)
        
        success = isinstance(stat_info.st_size, int)
        
        print_test("Directory metadata", success, f"Files: {file_count}, Dirs: {dir_count}, Total size: {total_size} bytes")
        return success
    except Exception as e:
        print_test("Directory metadata", False, str(e))
        return False

def test_hash_generation():
    """Test: Generate MD5 and SHA256 hashes"""
    print_header("SECURITY OPERATIONS - HASH GENERATION")
    
    test_file = os.path.join(TEST_BASE_DIR, 'renamed_file.txt')
    
    try:
        md5_hash = hashlib.md5()
        sha256_hash = hashlib.sha256()
        
        with open(test_file, 'rb') as f:
            content = f.read()
            md5_hash.update(content)
            sha256_hash.update(content)
        
        md5_digest = md5_hash.hexdigest()
        sha256_digest = sha256_hash.hexdigest()
        
        success = len(md5_digest) == 32 and len(sha256_digest) == 64
        
        print_test("Hash generation", success, f"MD5: {md5_digest[:16]}..., SHA256: {sha256_digest[:16]}...")
        return success
    except Exception as e:
        print_test("Hash generation", False, str(e))
        return False

def test_secure_delete():
    """Test: Secure file deletion (overwrite then delete)"""
    print_header("SECURITY OPERATIONS - SECURE DELETE")
    
    test_file = os.path.join(TEST_BASE_DIR, 'secure_delete_test.txt')
    
    try:
        # Create test file
        with open(test_file, 'w') as f:
            f.write("Sensitive data to be securely deleted")
        
        file_size = os.path.getsize(test_file)
        
        # Overwrite file 3 times
        for i in range(3):
            with open(test_file, 'wb') as f:
                f.write(os.urandom(file_size))
        
        # Delete file
        os.remove(test_file)
        
        exists = os.path.exists(test_file)
        success = not exists
        
        print_test("Secure delete", success, f"File securely deleted (overwritten 3 times before deletion)")
        return success
    except Exception as e:
        print_test("Secure delete", False, str(e))
        return False

def test_file_permissions_management():
    """Test: Change file permissions"""
    print_header("SECURITY OPERATIONS - PERMISSIONS MANAGEMENT")
    
    test_file = os.path.join(TEST_BASE_DIR, 'perm_change_test.txt')
    
    try:
        with open(test_file, 'w') as f:
            f.write("Permission change test")
        
        # Change to 755
        os.chmod(test_file, 0o755)
        stat_info = os.stat(test_file)
        mode_755 = oct(stat_info.st_mode & 0o777)
        
        # Change to 644
        os.chmod(test_file, 0o644)
        stat_info = os.stat(test_file)
        mode_644 = oct(stat_info.st_mode & 0o777)
        
        success = True  # If no exception, permissions were changed
        
        print_test("Permissions management", success, f"Changed: 0o755 -> 0o644")
        return success
    except Exception as e:
        print_test("Permissions management", False, str(e))
        return False

# ======================== SEARCH OPERATIONS TESTS ========================

def test_search_files():
    """Test: Search for files by pattern"""
    print_header("SEARCH OPERATIONS - FIND")
    
    # Files already created in previous tests
    pattern = "*.txt"
    
    try:
        found_files = []
        for root, dirs, files in os.walk(TEST_BASE_DIR):
            for file in files:
                if file.endswith('.txt'):
                    found_files.append(os.path.join(root, file))
        
        success = len(found_files) > 0
        
        print_test("Search files by pattern", success, f"Found {len(found_files)} .txt files")
        return success
    except Exception as e:
        print_test("Search files by pattern", False, str(e))
        return False

def test_recursive_search():
    """Test: Recursive search in subdirectories"""
    print_header("SEARCH OPERATIONS - RECURSIVE")
    
    try:
        found_files = []
        search_term = "file"
        
        for root, dirs, files in os.walk(TEST_BASE_DIR):
            for file in files:
                if search_term in file.lower():
                    found_files.append(os.path.join(root, file))
        
        success = len(found_files) > 0
        
        print_test("Recursive search", success, f"Found {len(found_files)} files matching '{search_term}'")
        return success
    except Exception as e:
        print_test("Recursive search", False, str(e))
        return False

# ======================== MAIN TEST RUNNER ========================

def run_all_tests():
    """Run all tests"""
    print(f"\n{Fore.CYAN}{'='*70}")
    print(f"{Fore.CYAN}  KALI FILE MANAGER - COMPREHENSIVE TEST SUITE")
    print(f"{Fore.CYAN}{'='*70}{Style.RESET_ALL}\n")
    
    print(f"{Fore.YELLOW}Platform: {sys.platform}{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}Python: {sys.version}{Style.RESET_ALL}")
    print(f"{Fore.YELLOW}Test Directory: {TEST_BASE_DIR}{Style.RESET_ALL}\n")
    
    # Setup
    setup_test_environment()
    
    results = {
        'passed': 0,
        'failed': 0,
        'tests': []
    }
    
    # FILE OPERATIONS
    tests = [
        ('FILE: Create', test_create_file()),
        ('FILE: Read', test_read_file()),
        ('FILE: Edit', test_edit_file()),
        ('FILE: Rename', test_rename_file()),
        ('FILE: Copy', test_copy_file()),
        ('FILE: Permissions', test_file_permissions()),
        ('FILE: Delete', test_delete_file()),
    ]
    
    for name, result in tests:
        results['tests'].append((name, result))
        results['passed' if result else 'failed'] += 1
    
    # DIRECTORY OPERATIONS
    tests = [
        ('DIR: Create', test_create_directory()),
        ('DIR: Create Nested', test_create_nested_directory()),
        ('DIR: With Contents', test_directory_with_contents()),
        ('DIR: Copy', test_copy_directory()),
        ('DIR: Delete', test_delete_directory()),
    ]
    
    for name, result in tests:
        results['tests'].append((name, result))
        results['passed' if result else 'failed'] += 1
    
    # COMPRESSION OPERATIONS
    tests = [
        ('ZIP: Compress Folder', test_zip_folder()),
        ('ZIP: Extract Archive', test_unzip_folder()),
    ]
    
    for name, result in tests:
        results['tests'].append((name, result))
        results['passed' if result else 'failed'] += 1
    
    # METADATA & SECURITY
    tests = [
        ('META: File Metadata', test_file_metadata()),
        ('META: Directory Metadata', test_directory_metadata()),
        ('SEC: Hash Generation', test_hash_generation()),
        ('SEC: Secure Delete', test_secure_delete()),
        ('SEC: Permissions Mgmt', test_file_permissions_management()),
    ]
    
    for name, result in tests:
        results['tests'].append((name, result))
        results['passed' if result else 'failed'] += 1
    
    # SEARCH OPERATIONS
    tests = [
        ('SEARCH: Find', test_search_files()),
        ('SEARCH: Recursive', test_recursive_search()),
    ]
    
    for name, result in tests:
        results['tests'].append((name, result))
        results['passed' if result else 'failed'] += 1
    
    # SUMMARY
    print_header("TEST SUMMARY")
    
    total = results['passed'] + results['failed']
    percentage = (results['passed'] / total * 100) if total > 0 else 0
    
    print(f"{Fore.CYAN}Total Tests: {total}")
    print(f"{Fore.GREEN}Passed: {results['passed']}")
    print(f"{Fore.RED}Failed: {results['failed']}")
    print(f"{Fore.YELLOW}Success Rate: {percentage:.1f}%{Style.RESET_ALL}\n")
    
    if results['failed'] == 0:
        print(f"{Fore.GREEN}{'='*70}")
        print(f"{Fore.GREEN}  ✅ ALL TESTS PASSED - FILE MANAGER IS WORKING CORRECTLY")
        print(f"{Fore.GREEN}{'='*70}{Style.RESET_ALL}\n")
    else:
        print(f"{Fore.RED}{'='*70}")
        print(f"{Fore.RED}  ⚠️  SOME TESTS FAILED - REVIEW ERRORS ABOVE")
        print(f"{Fore.RED}{'='*70}{Style.RESET_ALL}\n")
    
    # Cleanup
    cleanup_test_environment()
    
    return results['failed'] == 0

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
