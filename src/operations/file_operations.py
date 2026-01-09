import os
import shutil
from pathlib import Path
from colorama import Fore, Style
from tqdm import tqdm

class FileOperations:
    """Handle file operations"""
    
    def __init__(self, display):
        self.display = display
        self.last_operation = None
    
    def create_file(self, current_path, filename):
        """Create a new file"""
        file_path = os.path.join(current_path, filename)
        
        if os.path.exists(file_path):
            print(f"{Fore.YELLOW}[WARNING] File already exists: {filename}{Style.RESET_ALL}")
            return False
        
        try:
            with open(file_path, 'w') as f:
                pass
            print(f"{Fore.GREEN}File created: {filename}{Style.RESET_ALL}")
            self.last_operation = ('create_file', file_path)
            return True
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to create file: {e}{Style.RESET_ALL}")
            return False
    
    def delete_file(self, current_path, filename):
        """Delete a file"""
        file_path = os.path.join(current_path, filename)
        
        if not os.path.exists(file_path):
            print(f"{Fore.RED}[ERROR] File not found: {filename}{Style.RESET_ALL}")
            return False
        
        if os.path.isdir(file_path):
            print(f"{Fore.RED}[ERROR] '{filename}' is a directory. Use 'rmdir' instead.{Style.RESET_ALL}")
            return False
        
        try:
            # Get file size before deletion
            file_size = os.path.getsize(file_path)
            size_str = self.display.format_size(file_size)
            
            # Confirm deletion
            confirm = input(f"{Fore.YELLOW}Delete file '{filename}' ({size_str})? (y/N): {Style.RESET_ALL}")
            if confirm.lower() == 'y':
                os.remove(file_path)
                
                # Verify deletion
                if not os.path.exists(file_path):
                    print(f"{Fore.GREEN}✅ File successfully deleted: {filename}{Style.RESET_ALL}")
                    self.last_operation = ('delete_file', file_path)
                    return True
                else:
                    print(f"{Fore.RED}[ERROR] File still exists after deletion attempt: {filename}{Style.RESET_ALL}")
                    return False
            else:
                print(f"{Fore.YELLOW}[INFO] Deletion cancelled{Style.RESET_ALL}")
                return False
        except PermissionError:
            print(f"{Fore.RED}[ERROR] Permission denied: Cannot delete {filename}{Style.RESET_ALL}")
            return False
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to delete file: {e}{Style.RESET_ALL}")
            return False
    
    def rename_item(self, current_path, old_name, new_name):
        """Rename a file or directory"""
        old_path = os.path.join(current_path, old_name)
        new_path = os.path.join(current_path, new_name)
        
        if not os.path.exists(old_path):
            print(f"{Fore.RED}[ERROR] Item not found: {old_name}{Style.RESET_ALL}")
            return False
        
        if os.path.exists(new_path):
            print(f"{Fore.RED}[ERROR] Item already exists: {new_name}{Style.RESET_ALL}")
            return False
        
        try:
            os.rename(old_path, new_path)
            print(f"{Fore.GREEN}Renamed: {old_name} → {new_name}{Style.RESET_ALL}")
            self.last_operation = ('rename', old_path, new_path)
            return True
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to rename: {e}{Style.RESET_ALL}")
            return False
    
    def copy_item(self, current_path, source, destination):
        """Copy a file or directory"""
        src_path = os.path.join(current_path, source)
        dest_path = destination if os.path.isabs(destination) else os.path.join(current_path, destination)
        
        if not os.path.exists(src_path):
            print(f"{Fore.RED}[ERROR] Source not found: {source}{Style.RESET_ALL}")
            return False, None
        
        try:
            if os.path.isdir(src_path):
                # Copy directory with progress bar
                self._copy_directory_with_progress(src_path, dest_path)
            else:
                # Copy file with progress bar
                self._copy_file_with_progress(src_path, dest_path)
            
            print(f"{Fore.GREEN}Copied: {source} → {destination}{Style.RESET_ALL}")
            self.last_operation = ('copy', src_path, dest_path)
            return True, dest_path
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to copy: {e}{Style.RESET_ALL}")
            return False, None
    
    def _copy_file_with_progress(self, src, dst):
        """Copy file with progress bar"""
        total_size = os.path.getsize(src)
        
        with open(src, 'rb') as fsrc:
            with open(dst, 'wb') as fdst:
                with tqdm(total=total_size, unit='B', unit_scale=True, desc=f"Copying {os.path.basename(src)}") as pbar:
                    while True:
                        buf = fsrc.read(1024 * 1024)  # 1MB chunks
                        if not buf:
                            break
                        fdst.write(buf)
                        pbar.update(len(buf))
    
    def _copy_directory_with_progress(self, src, dst):
        """Copy directory with progress bar"""
        # First, count total files and size
        total_files = 0
        total_size = 0
        
        for root, dirs, files in os.walk(src):
            total_files += len(files)
            for file in files:
                file_path = os.path.join(root, file)
                total_size += os.path.getsize(file_path)
        
        # Create destination directory
        os.makedirs(dst, exist_ok=True)
        
        # Copy with progress
        copied_files = 0
        copied_size = 0
        
        with tqdm(total=total_size, unit='B', unit_scale=True, desc=f"Copying {os.path.basename(src)}") as pbar:
            for root, dirs, files in os.walk(src):
                # Create directories
                rel_path = os.path.relpath(root, src)
                dest_dir = os.path.join(dst, rel_path)
                os.makedirs(dest_dir, exist_ok=True)
                
                # Copy files
                for file in files:
                    src_file = os.path.join(root, file)
                    dst_file = os.path.join(dest_dir, file)
                    
                    file_size = os.path.getsize(src_file)
                    
                    with open(src_file, 'rb') as fsrc:
                        with open(dst_file, 'wb') as fdst:
                            shutil.copyfileobj(fsrc, fdst)
                    
                    copied_files += 1
                    copied_size += file_size
                    pbar.update(file_size)
    
    def move_item(self, current_path, source, destination):
        """Move a file or directory"""
        src_path = os.path.join(current_path, source)
        dest_path = destination if os.path.isabs(destination) else os.path.join(current_path, destination)
        
        if not os.path.exists(src_path):
            print(f"{Fore.RED}[ERROR] Source not found: {source}{Style.RESET_ALL}")
            return False, None
        
        try:
            shutil.move(src_path, dest_path)
            print(f"{Fore.GREEN}Moved: {source} → {destination}{Style.RESET_ALL}")
            self.last_operation = ('move', src_path, dest_path)
            return True, dest_path
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to move: {e}{Style.RESET_ALL}")
            return False, None