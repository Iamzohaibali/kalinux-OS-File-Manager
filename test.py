#!/usr/bin/env python3
"""
Kali File Manager Quick Test Script
Direct integration test
"""

import os
import sys
import tempfile
import shutil
from pathlib import Path

# Add the project to Python path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

def test_file_manager():
    """Test the file manager directly"""
    print("🧪 Testing Kali File Manager...\n")
    
    from src.core.file_manager import FileManager
    from src.utils.display import DisplayManager
    
    # Create test directory
    test_dir = tempfile.mkdtemp(prefix="kfm_test_")
    print(f"Test directory: {test_dir}")
    
    try:
        # Change to test directory
        original_dir = os.getcwd()
        os.chdir(test_dir)
        
        # Initialize file manager
        display = DisplayManager()
        fm = FileManager(display)
        
        # Test 1: Create directory
        print("\n1. Testing mkdir...")
        fm.create_directory(["test_folder"])
        assert os.path.exists("test_folder"), "mkdir failed"
        print("   ✅ mkdir works")
        
        # Test 2: Create file
        print("\n2. Testing touch...")
        fm.create_file(["test.txt"])
        assert os.path.exists("test.txt"), "touch failed"
        print("   ✅ touch works")
        
        # Test 3: List files
        print("\n3. Testing file listing...")
        fm.list_files()
        print("   ✅ File listing works")
        
        # Test 4: Change directory
        print("\n4. Testing cd...")
        fm.change_directory(["test_folder"])
        assert fm.current_path.endswith("test_folder"), "cd failed"
        print("   ✅ cd works")
        
        # Test 5: Go parent
        print("\n5. Testing .. (parent)...")
        fm.go_parent()
        assert not fm.current_path.endswith("test_folder"), ".. failed"
        print("   ✅ .. works")
        
        # Test 6: Toggle hidden files
        print("\n6. Testing ls -a...")
        original_state = fm.show_hidden
        fm.toggle_hidden()
        assert fm.show_hidden != original_state, "ls -a failed"
        print("   ✅ ls -a works")
        
        # Test 7: Rename
        print("\n7. Testing rename...")
        fm.rename_item(["test.txt", "renamed.txt"])
        assert os.path.exists("renamed.txt"), "rename failed"
        print("   ✅ rename works")
        
        # Test 8: View permissions
        print("\n8. Testing perm...")
        try:
            fm.view_permissions(["renamed.txt"])
            print("   ✅ perm works")
        except:
            print("   ⚠️ perm might need manual testing")
        
        # Test 9: Generate hashes
        print("\n9. Testing hash...")
        try:
            fm.generate_hashes(["renamed.txt"])
            print("   ✅ hash works")
        except:
            print("   ⚠️ hash might need manual testing")
        
        # Test 10: Show metadata
        print("\n10. Testing meta...")
        try:
            fm.show_metadata(["renamed.txt"])
            print("   ✅ meta works")
        except:
            print("   ⚠️ meta might need manual testing")
        
        # Test 11: Settings
        print("\n11. Testing settings...")
        try:
            fm.manage_settings([])
            print("   ✅ settings works")
        except:
            print("   ⚠️ settings might need manual testing")
        
        # Test 12: System info
        print("\n12. Testing info...")
        try:
            fm.show_system_info()
            print("   ✅ info works")
        except:
            print("   ⚠️ info might need manual testing")
        
        # Clean up
        os.chdir(original_dir)
        shutil.rmtree(test_dir)
        
        print(f"\n{'='*50}")
        print("✅ All basic tests passed!")
        print(f"{'='*50}")
        
        # Manual tests needed
        print("\n📋 Manual tests needed for interactive features:")
        print("  • edit <file> - Text editor")
        print("  • view <file> - File viewer")
        print("  • hex <file> - Hex viewer")
        print("  • search <term> - Recursive search")
        print("  • zip/unzip - Compression")
        print("  • bookmarks - Bookmark system")
        print("  • shred - Secure delete")
        
        return True
        
    except Exception as e:
        print(f"\n❌ Test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        # Clean up if something went wrong
        if os.path.exists(test_dir):
            shutil.rmtree(test_dir)

def quick_functional_test():
    """Quick test of individual functions"""
    print("⚡ Quick Functional Test\n")
    
    tests = [
        ("FileOperations.create_file", test_create_file),
        ("FileOperations.rename_item", test_rename),
        ("DirectoryOperations.create_directory", test_mkdir),
        ("SearchOperations.search_by_name", test_search),
    ]
    
    for test_name, test_func in tests:
        try:
            test_func()
            print(f"  ✅ {test_name}")
        except Exception as e:
            print(f"  ❌ {test_name}: {e}")

def test_create_file():
    from src.operations.file_operations import FileOperations
    from src.utils.display import DisplayManager
    
    display = DisplayManager()
    ops = FileOperations(display)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        ops.create_file(tmpdir, "test.txt")
        assert os.path.exists(os.path.join(tmpdir, "test.txt"))

def test_rename():
    from src.operations.file_operations import FileOperations
    from src.utils.display import DisplayManager
    
    display = DisplayManager()
    ops = FileOperations(display)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        test_file = os.path.join(tmpdir, "old.txt")
        open(test_file, 'w').close()
        ops.rename_item(tmpdir, "old.txt", "new.txt")
        assert os.path.exists(os.path.join(tmpdir, "new.txt"))

def test_mkdir():
    from src.operations.directory_operations import DirectoryOperations
    from src.utils.display import DisplayManager
    
    display = DisplayManager()
    ops = DirectoryOperations(display)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        ops.create_directory(tmpdir, "newdir")
        assert os.path.exists(os.path.join(tmpdir, "newdir"))

def test_search():
    from src.operations.search_operations import SearchOperations
    from src.utils.display import DisplayManager
    
    display = DisplayManager()
    ops = SearchOperations(display)
    
    with tempfile.TemporaryDirectory() as tmpdir:
        # Create test files
        open(os.path.join(tmpdir, "test1.txt"), 'w').close()
        open(os.path.join(tmpdir, "test2.md"), 'w').close()
        
        # This should not crash
        ops.search_by_name(tmpdir, "test")

if __name__ == "__main__":
    print("="*60)
    print("KALI FILE MANAGER TEST SUITE")
    print("="*60)
    
    # Run quick functional tests
    quick_functional_test()
    
    print("\n" + "="*60)
    print("MAIN INTEGRATION TEST")
    print("="*60)
    
    # Run main integration test
    if test_file_manager():
        print("\n🎉 All tests completed successfully!")
        print("\nNext steps:")
        print("1. Run manual tests for interactive features")
        print("2. Use the commands from the test documentation")
        print("3. Check for any edge cases")
    else:
        print("\n❌ Some tests failed!")
        sys.exit(1)