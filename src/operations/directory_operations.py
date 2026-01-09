import os
import shutil
from colorama import Fore, Style

class DirectoryOperations:
    """Handle directory operations"""
    
    def __init__(self, display):
        self.display = display
    
    def create_directory(self, current_path, dirname):
        """Create a new directory"""
        dir_path = os.path.join(current_path, dirname)
        
        if os.path.exists(dir_path):
            print(f"{Fore.YELLOW}[WARNING] Directory already exists: {dirname}{Style.RESET_ALL}")
            return False
        
        try:
            os.makedirs(dir_path, exist_ok=True)
            print(f"{Fore.GREEN}Directory created: {dirname}{Style.RESET_ALL}")
            return True
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to create directory: {e}{Style.RESET_ALL}")
            return False
    
    def delete_directory(self, current_path, dirname):
        """Delete a directory recursively"""
        dir_path = os.path.join(current_path, dirname)
        
        if not os.path.exists(dir_path):
            print(f"{Fore.RED}[ERROR] Directory not found: {dirname}{Style.RESET_ALL}")
            return False
        
        if not os.path.isdir(dir_path):
            print(f"{Fore.RED}[ERROR] '{dirname}' is not a directory{Style.RESET_ALL}")
            return False
        
        try:
            # Show directory size and contents
            total_size = 0
            file_count = 0
            dir_count = 0
            
            for root, dirs, files in os.walk(dir_path):
                dir_count += len(dirs)
                file_count += len(files)
                for file in files:
                    file_path = os.path.join(root, file)
                    total_size += os.path.getsize(file_path)
            
            size_str = self.display.format_size(total_size)
            
            # Confirm deletion
            print(f"{Fore.RED}[WARNING] Directory contains:{Style.RESET_ALL}")
            print(f"  Files: {file_count}")
            print(f"  Directories: {dir_count}")
            print(f"  Total size: {size_str}")
            
            confirm = input(f"{Fore.RED}Delete directory '{dirname}' and all contents? (y/N): {Style.RESET_ALL}")
            
            if confirm.lower() == 'y':
                shutil.rmtree(dir_path)
                
                # Verify deletion
                if not os.path.exists(dir_path):
                    print(f"{Fore.GREEN}✅ Directory successfully deleted: {dirname}{Style.RESET_ALL}")
                    return True
                else:
                    print(f"{Fore.RED}[ERROR] Directory still exists after deletion attempt: {dirname}{Style.RESET_ALL}")
                    return False
            else:
                print(f"{Fore.YELLOW}[INFO] Deletion cancelled{Style.RESET_ALL}")
                return False
        except PermissionError:
            print(f"{Fore.RED}[ERROR] Permission denied: Cannot delete {dirname}{Style.RESET_ALL}")
            return False
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to delete directory: {e}{Style.RESET_ALL}")
            return False