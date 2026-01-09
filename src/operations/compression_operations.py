import os
import zipfile
from pathlib import Path
from colorama import Fore, Style
from tqdm import tqdm

class CompressionOperations:
    """Handle compression operations"""
    
    def __init__(self, display):
        self.display = display
    
    def zip_folder(self, current_path, folder_name):
        """Compress folder to ZIP"""
        folder_path = os.path.join(current_path, folder_name)
        zip_path = os.path.join(current_path, f"{folder_name}.zip")
        
        if not os.path.exists(folder_path):
            print(f"{Fore.RED}[ERROR] Folder not found: {folder_name}{Style.RESET_ALL}")
            return
        
        if not os.path.isdir(folder_path):
            print(f"{Fore.RED}[ERROR] '{folder_name}' is not a directory{Style.RESET_ALL}")
            return
        
        try:
            print(f"\n{Fore.CYAN}📦 Compressing folder: {folder_name}{Style.RESET_ALL}")
            
            # Count files and calculate total size
            total_files = 0
            total_size = 0
            
            for root, dirs, files in os.walk(folder_path):
                total_files += len(files)
                for file in files:
                    file_path = os.path.join(root, file)
                    total_size += os.path.getsize(file_path)
            
            print(f"  Files to compress: {total_files}")
            print(f"  Total size: {self.display.format_size(total_size)}")
            
            # Create ZIP with progress bar
            with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                processed_size = 0
                
                with tqdm(total=total_size, unit='B', unit_scale=True, desc="Compressing") as pbar:
                    for root, dirs, files in os.walk(folder_path):
                        for file in files:
                            file_path = os.path.join(root, file)
                            arcname = os.path.relpath(file_path, folder_path)
                            
                            file_size = os.path.getsize(file_path)
                            zipf.write(file_path, arcname)
                            
                            processed_size += file_size
                            pbar.update(file_size)
            
            zip_size = os.path.getsize(zip_path)
            compression_ratio = (1 - (zip_size / total_size)) * 100 if total_size > 0 else 0
            
            print(f"\n{Fore.GREEN}✅ Compression complete!{Style.RESET_ALL}")
            print(f"  Output: {os.path.basename(zip_path)}")
            print(f"  Size: {self.display.format_size(zip_size)}")
            print(f"  Compression: {compression_ratio:.1f}%")
            
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to compress folder: {e}{Style.RESET_ALL}")
    
    def extract_zip(self, current_path, filename):
        """Extract ZIP archive"""
        zip_path = os.path.join(current_path, filename)
        
        if not os.path.exists(zip_path):
            print(f"{Fore.RED}[ERROR] File not found: {filename}{Style.RESET_ALL}")
            return
        
        if not zipfile.is_zipfile(zip_path):
            print(f"{Fore.RED}[ERROR] Not a valid ZIP file: {filename}{Style.RESET_ALL}")
            return
        
        try:
            print(f"\n{Fore.CYAN}📦 Extracting: {filename}{Style.RESET_ALL}")
            
            # Get ZIP info
            with zipfile.ZipFile(zip_path, 'r') as zipf:
                file_list = zipf.namelist()
                total_files = len(file_list)
                
                print(f"  Files in archive: {total_files}")
                
                # Extract with progress bar
                with tqdm(total=total_files, desc="Extracting") as pbar:
                    for file in file_list:
                        zipf.extract(file, current_path)
                        pbar.update(1)
            
            print(f"\n{Fore.GREEN}✅ Extraction complete!{Style.RESET_ALL}")
            print(f"  Extracted {total_files} files to: {current_path}")
            
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to extract ZIP: {e}{Style.RESET_ALL}")