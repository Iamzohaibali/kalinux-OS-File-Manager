import os
import hashlib
import random
import string
from colorama import Fore, Style

class SecurityOperations:
    """Handle security operations"""
    
    def __init__(self, display):
        self.display = display
    
    def generate_hashes(self, current_path, filename):
        """Generate MD5 and SHA256 hashes for a file"""
        file_path = os.path.join(current_path, filename)
        
        if not os.path.exists(file_path):
            print(f"{Fore.RED}[ERROR] File not found: {filename}{Style.RESET_ALL}")
            return
        
        if os.path.isdir(file_path):
            print(f"{Fore.RED}[ERROR] '{filename}' is a directory{Style.RESET_ALL}")
            return
        
        try:
            print(f"\n{Fore.CYAN}🔒 Generating hashes for: {filename}{Style.RESET_ALL}")
            
            # Read file in chunks for large files
            md5_hash = hashlib.md5()
            sha256_hash = hashlib.sha256()
            
            with open(file_path, 'rb') as f:
                # Read and update hash in chunks
                for chunk in iter(lambda: f.read(4096), b""):
                    md5_hash.update(chunk)
                    sha256_hash.update(chunk)
            
            md5_digest = md5_hash.hexdigest()
            sha256_digest = sha256_hash.hexdigest()
            
            print(f"\n{Fore.GREEN}MD5:{Style.RESET_ALL}")
            print(f"  {md5_digest}")
            print(f"\n{Fore.GREEN}SHA256:{Style.RESET_ALL}")
            print(f"  {sha256_digest}")
            print(f"\n{Fore.GREEN}File size: {self.display.format_size(os.path.getsize(file_path))}{Style.RESET_ALL}")
            
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to generate hashes: {e}{Style.RESET_ALL}")
    
    def secure_delete(self, current_path, filename, passes=3):
        """Securely delete file by overwriting before deletion"""
        file_path = os.path.join(current_path, filename)
        
        if not os.path.exists(file_path):
            print(f"{Fore.RED}[ERROR] File not found: {filename}{Style.RESET_ALL}")
            return
        
        if os.path.isdir(file_path):
            print(f"{Fore.RED}[ERROR] '{filename}' is a directory{Style.RESET_ALL}")
            return
        
        try:
            file_size = os.path.getsize(file_path)
            print(f"\n{Fore.RED}⚠️  SECURE DELETE - File will be overwritten {passes} times before deletion{Style.RESET_ALL}")
            print(f"  File: {filename}")
            print(f"  Size: {self.display.format_size(file_size)}")
            print(f"  Path: {file_path}")
            
            confirm = input(f"\n{Fore.RED}Are you absolutely sure? This cannot be undone! (type 'DELETE' to confirm): {Style.RESET_ALL}")
            
            if confirm != 'DELETE':
                print(f"{Fore.YELLOW}Cancelled{Style.RESET_ALL}")
                return
            
            # Overwrite file multiple times
            print(f"\n{Fore.YELLOW}Overwriting file...{Style.RESET_ALL}")
            
            for pass_num in range(passes):
                print(f"  Pass {pass_num + 1}/{passes}...")
                
                # Generate random data
                overwrite_data = os.urandom(min(1024 * 1024, file_size))  # 1MB chunks or file size
                
                with open(file_path, 'wb') as f:
                    # Write random data in chunks
                    bytes_written = 0
                    while bytes_written < file_size:
                        chunk_size = min(len(overwrite_data), file_size - bytes_written)
                        f.write(overwrite_data[:chunk_size])
                        bytes_written += chunk_size
                    f.flush()
                    os.fsync(f.fileno())
            
            # Delete file
            os.remove(file_path)
            
            # Try to overwrite the filename in directory (optional)
            try:
                # This is a best-effort attempt
                dir_path = os.path.dirname(file_path)
                temp_file = os.path.join(dir_path, 'temp_delete_' + ''.join(random.choices(string.ascii_letters, k=10)))
                with open(temp_file, 'w') as f:
                    f.write('')
                os.remove(temp_file)
            except:
                pass
            
            print(f"\n{Fore.GREEN}✅ File securely deleted: {filename}{Style.RESET_ALL}")
            
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to securely delete file: {e}{Style.RESET_ALL}")