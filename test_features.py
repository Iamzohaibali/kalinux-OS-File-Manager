#!/usr/bin/env python3
"""
Test script to verify all file manager features
This script tests various operations to ensure they work correctly
"""

import os
import sys

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    try:
        from src.core.file_manager import FileManager
        from src.core.bookmark_manager import BookmarkManager
        from src.core.history_manager import HistoryManager
        from src.operations.file_operations import FileOperations
        from src.operations.directory_operations import DirectoryOperations
        from src.operations.search_operations import SearchOperations
        from src.operations.security_operations import SecurityOperations
        from src.operations.compression_operations import CompressionOperations
        from src.features.file_viewer import FileViewer
        from src.features.hex_viewer import HexViewer
        from src.features.metadata_viewer import MetadataViewer
        from src.features.permissions_manager import PermissionsManager
        from src.utils.display import DisplayManager
        from src.utils.helpers import Helpers
        from src.utils.validators import Validators, PathSanitizer
        from src.config.settings import Settings, SettingsManager
        print("✅ All imports successful!")
        return True
    except Exception as e:
        print(f"❌ Import error: {e}")
        return False

def test_validators():
    """Test validation functions"""
    print("\nTesting validators...")
    try:
        from src.utils.validators import Validators
        
        # Test filename validation
        valid, msg = Validators.validate_filename("test.txt")
        assert valid, "Valid filename failed"
        
        valid, msg = Validators.validate_filename("../../../etc/passwd")
        assert not valid, "Invalid filename passed"
        
        # Test search pattern
        valid, msg = Validators.validate_search_pattern("*.py")
        assert valid, "Valid pattern failed"
        
        valid, msg = Validators.validate_search_pattern("test")
        assert valid, "Simple pattern failed"
        
        # Test permission string
        valid, msg = Validators.validate_permission_string("755")
        assert valid, "Valid permission failed"
        
        valid, msg = Validators.validate_permission_string("+x")
        assert valid, "Symbolic permission failed"
        
        print("✅ Validator tests passed!")
        return True
    except Exception as e:
        print(f"❌ Validator test error: {e}")
        return False

def test_helpers():
    """Test helper functions"""
    print("\nTesting helpers...")
    try:
        from src.utils.helpers import Helpers
        from src.utils.display import DisplayManager
        
        # Test system info
        info = Helpers.get_system_info()
        assert 'system' in info, "System info missing 'system'"
        
        # Test display manager
        display = DisplayManager()
        size_str = display.format_size(1024)
        assert '1.0' in size_str or '1024' in size_str, f"Size formatting failed: {size_str}"
        
        print("✅ Helper tests passed!")
        return True
    except Exception as e:
        print(f"❌ Helper test error: {e}")
        return False

def test_file_operations():
    """Test file operations in test_area"""
    print("\nTesting file operations...")
    try:
        from src.operations.file_operations import FileOperations
        from src.utils.display import DisplayManager
        
        display = DisplayManager()
        file_ops = FileOperations(display)
        
        # Create a test file
        test_dir = os.path.join(os.path.dirname(__file__), "test_area")
        os.makedirs(test_dir, exist_ok=True)
        
        print("  - Testing file creation...")
        file_ops.create_file(test_dir, "test_file.txt")
        
        test_file = os.path.join(test_dir, "test_file.txt")
        assert os.path.exists(test_file), "File creation failed"
        
        print("✅ File operation tests passed!")
        return True
    except Exception as e:
        print(f"❌ File operation test error: {e}")
        return False

def test_compression():
    """Test compression operations"""
    print("\nTesting compression...")
    try:
        from src.operations.compression_operations import CompressionOperations
        from src.utils.display import DisplayManager
        
        display = DisplayManager()
        comp_ops = CompressionOperations(display)
        
        # Create test folder structure
        test_dir = os.path.join(os.path.dirname(__file__), "test_area")
        test_folder = os.path.join(test_dir, "test_compress")
        os.makedirs(test_folder, exist_ok=True)
        
        # Create test files
        with open(os.path.join(test_folder, "file1.txt"), 'w') as f:
            f.write("Test content 1")
        with open(os.path.join(test_folder, "file2.txt"), 'w') as f:
            f.write("Test content 2")
        
        print("  - Testing ZIP compression...")
        comp_ops.zip_folder(test_dir, "test_compress")
        
        zip_file = os.path.join(test_dir, "test_compress.zip")
        assert os.path.exists(zip_file), "ZIP creation failed"
        
        print("✅ Compression tests passed!")
        return True
    except Exception as e:
        print(f"❌ Compression test error: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_search():
    """Test search operations"""
    print("\nTesting search operations...")
    try:
        from src.operations.search_operations import SearchOperations
        from src.utils.display import DisplayManager
        
        display = DisplayManager()
        search_ops = SearchOperations(display)
        
        test_dir = os.path.join(os.path.dirname(__file__), "test_area")
        
        print("  - Testing file search...")
        # This will print results, we just verify it doesn't crash
        search_ops.search_by_name(test_dir, "test")
        
        print("✅ Search tests passed!")
        return True
    except Exception as e:
        print(f"❌ Search test error: {e}")
        return False

def main():
    """Run all tests"""
    print("="*60)
    print("KALI FILE MANAGER - FEATURE TESTS")
    print("="*60)
    
    results = []
    
    results.append(("Imports", test_imports()))
    results.append(("Validators", test_validators()))
    results.append(("Helpers", test_helpers()))
    results.append(("File Operations", test_file_operations()))
    results.append(("Compression", test_compression()))
    results.append(("Search", test_search()))
    
    print("\n" + "="*60)
    print("TEST RESULTS SUMMARY")
    print("="*60)
    
    for name, passed in results:
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{name:20} {status}")
    
    total_tests = len(results)
    passed_tests = sum(1 for _, passed in results if passed)
    
    print("="*60)
    print(f"TOTAL: {passed_tests}/{total_tests} tests passed")
    print("="*60)
    
    return passed_tests == total_tests

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
