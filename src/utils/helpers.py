"""
Helper functions for file operations and system utilities
"""

import os
import sys
import stat
import platform
import subprocess
import shlex
from datetime import datetime
from pathlib import Path
from typing import Union, List, Tuple, Optional
from colorama import Fore, Style

class Helpers:
    """Collection of helper functions"""
    
    @staticmethod
    def is_writable(path: Union[str, Path]) -> bool:
        """Check if a path is writable by current user"""
        try:
            # Try to create a temporary file
            test_file = Path(path) / ".kfm_write_test"
            test_file.touch()
            test_file.unlink()
            return True
        except (PermissionError, OSError):
            return False
    
    @staticmethod
    def get_home_dir() -> str:
        """Get user's home directory"""
        return str(Path.home())
    
    @staticmethod
    def get_desktop_dir() -> str:
        """Get desktop directory path"""
        home = Path.home()
        # Check common desktop locations
        desktop_paths = [
            home / "Desktop",
            home / "desktop",
            home / "Escritorio",  # Spanish
            home / "Bureau",  # French
            home / "Schreibtisch",  # German
        ]
        
        for path in desktop_paths:
            if path.exists() and path.is_dir():
                return str(path)
        
        # Fallback to home directory
        return str(home)
    
    @staticmethod
    def get_downloads_dir() -> str:
        """Get downloads directory path"""
        home = Path.home()
        # Check common downloads locations
        download_paths = [
            home / "Downloads",
            home / "downloads",
            home / "Descargas",  # Spanish
            home / "Téléchargements",  # French
            home / "Downloads",  # German
        ]
        
        for path in download_paths:
            if path.exists() and path.is_dir():
                return str(path)
        
        # Fallback to home directory
        return str(home)
    
    @staticmethod
    def get_system_info() -> dict:
        """Get system information"""
        info = {
            "system": platform.system(),
            "release": platform.release(),
            "version": platform.version(),
            "machine": platform.machine(),
            "processor": platform.processor(),
            "python_version": platform.python_version(),
        }
        return info
    
    @staticmethod
    def get_disk_usage(path: str) -> dict:
        """Get disk usage information for a path"""
        try:
            statvfs = os.statvfs(path)
            
            # Calculate sizes
            total = statvfs.f_frsize * statvfs.f_blocks
            free = statvfs.f_frsize * statvfs.f_bfree
            available = statvfs.f_frsize * statvfs.f_bavail
            used = total - free
            
            # Calculate percentages
            used_percent = (used / total) * 100 if total > 0 else 0
            free_percent = 100 - used_percent
            
            return {
                "total": total,
                "used": used,
                "free": free,
                "available": available,
                "used_percent": used_percent,
                "free_percent": free_percent,
                "inodes_total": statvfs.f_files,
                "inodes_free": statvfs.f_ffree,
                "inodes_used": statvfs.f_files - statvfs.f_ffree,
            }
        except Exception:
            return {}
    
    @staticmethod
    def format_disk_usage(usage: dict) -> str:
        """Format disk usage information for display"""
        if not usage:
            return "Disk usage information unavailable"
        
        from .display import DisplayManager
        display = DisplayManager()
        
        lines = [
            f"{Fore.CYAN}💽 Disk Usage:{Style.RESET_ALL}",
            f"  Total: {display.format_size(usage['total'])}",
            f"  Used:  {display.format_size(usage['used'])} ({usage['used_percent']:.1f}%)",
            f"  Free:  {display.format_size(usage['free'])} ({usage['free_percent']:.1f}%)",
            f"  Available: {display.format_size(usage['available'])}",
            f"  Inodes: {usage['inodes_used']:,} used, {usage['inodes_free']:,} free",
        ]
        
        # Add a simple progress bar
        bar_width = 30
        used_bars = int((usage['used_percent'] / 100) * bar_width)
        free_bars = bar_width - used_bars
        
        bar = f"{Fore.RED}█" * used_bars + f"{Fore.GREEN}█" * free_bars
        lines.append(f"  Usage: [{bar}] {usage['used_percent']:.1f}%")
        
        return "\n".join(lines)
    
    @staticmethod
    def is_symlink(path: str) -> bool:
        """Check if path is a symbolic link"""
        return os.path.islink(path)
    
    @staticmethod
    def get_symlink_target(path: str) -> Optional[str]:
        """Get target of symbolic link"""
        try:
            return os.readlink(path)
        except (OSError, AttributeError):
            return None
    
    @staticmethod
    def get_mime_type(filepath: str) -> Optional[str]:
        """Get MIME type of file"""
        import mimetypes
        mimetypes.init()
        
        mime_type, encoding = mimetypes.guess_type(filepath)
        return mime_type
    
    @staticmethod
    def is_binary_file(filepath: str) -> bool:
        """Check if file is likely binary"""
        try:
            with open(filepath, 'rb') as f:
                chunk = f.read(1024)
                # Check for null bytes (common in binary files)
                if b'\x00' in chunk:
                    return True
                
                # Check if chunk is valid UTF-8
                try:
                    chunk.decode('utf-8')
                except UnicodeDecodeError:
                    return True
                
                return False
        except Exception:
            return False
    
    @staticmethod
    def get_file_encoding(filepath: str) -> str:
        """Try to detect file encoding"""
        import chardet
        
        try:
            with open(filepath, 'rb') as f:
                raw_data = f.read(10000)  # Read first 10KB for detection
                result = chardet.detect(raw_data)
                return result.get('encoding', 'utf-8') # type: ignore
        except Exception:
            return 'utf-8'
    
    @staticmethod
    def run_command(cmd: str, capture_output: bool = True) -> Tuple[int, str, str]:
        """
        Run a shell command safely
        
        Returns: (return_code, stdout, stderr)
        """
        try:
            if capture_output:
                result = subprocess.run(
                    shlex.split(cmd),
                    capture_output=True,
                    text=True,
                    timeout=30
                )
                return result.returncode, result.stdout, result.stderr
            else:
                result = subprocess.run(
                    shlex.split(cmd),
                    timeout=30
                )
                return result.returncode, "", ""
        except subprocess.TimeoutExpired:
            return -1, "", "Command timed out after 30 seconds"
        except Exception as e:
            return -1, "", str(e)
    
    @staticmethod
    def get_file_age(filepath: str) -> dict:
        """Get file age information"""
        try:
            stat_info = os.stat(filepath)
            current_time = datetime.now().timestamp()
            
            created_time = stat_info.st_ctime
            modified_time = stat_info.st_mtime
            accessed_time = stat_info.st_atime
            
            # Calculate ages in seconds
            created_age = current_time - created_time
            modified_age = current_time - modified_time
            accessed_age = current_time - accessed_time
            
            # Convert to human readable
            def format_age(seconds: float) -> str:
                if seconds < 60:
                    return f"{int(seconds)} seconds"
                elif seconds < 3600:
                    return f"{int(seconds/60)} minutes"
                elif seconds < 86400:
                    return f"{int(seconds/3600)} hours"
                elif seconds < 2592000:  # 30 days
                    return f"{int(seconds/86400)} days"
                elif seconds < 31536000:  # 365 days
                    return f"{int(seconds/2592000)} months"
                else:
                    return f"{int(seconds/31536000)} years"
            
            return {
                "created": created_time,
                "modified": modified_time,
                "accessed": accessed_time,
                "created_age": format_age(created_age),
                "modified_age": format_age(modified_age),
                "accessed_age": format_age(accessed_age),
                "is_old": modified_age > 86400 * 30,  # Older than 30 days
                "is_recent": modified_age < 3600,  # Modified in last hour
            }
        except Exception:
            return {}
    
    @staticmethod
    def find_duplicate_files(directory: str) -> List[List[str]]:
        """
        Find duplicate files by size and hash
        
        Returns: List of lists where each sublist contains paths of identical files
        """
        import hashlib
        
        # Group files by size first
        size_map = {}
        for root, dirs, files in os.walk(directory):
            for file in files:
                filepath = os.path.join(root, file)
                try:
                    size = os.path.getsize(filepath)
                    if size > 0:  # Ignore empty files
                        size_map.setdefault(size, []).append(filepath)
                except (OSError, PermissionError):
                    continue
        
        # For files with same size, compute hash to confirm duplicates
        duplicates = []
        
        for size, filepaths in size_map.items():
            if len(filepaths) > 1:
                hash_map = {}
                
                for filepath in filepaths:
                    try:
                        # Compute MD5 hash
                        with open(filepath, 'rb') as f:
                            file_hash = hashlib.md5()
                            while chunk := f.read(8192):
                                file_hash.update(chunk)
                            file_hash = file_hash.hexdigest()
                        
                        hash_map.setdefault(file_hash, []).append(filepath)
                    except (OSError, PermissionError):
                        continue
                
                # Add groups of files with same hash to duplicates
                for same_files in hash_map.values():
                    if len(same_files) > 1:
                        duplicates.append(same_files)
        
        return duplicates
    
    @staticmethod
    def create_timestamped_backup(filepath: str) -> Optional[str]:
        """Create a timestamped backup of a file"""
        try:
            if not os.path.exists(filepath):
                return None
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_path = f"{filepath}.backup_{timestamp}"
            
            import shutil
            shutil.copy2(filepath, backup_path)
            
            return backup_path
        except Exception:
            return None
    
    @staticmethod
    def get_terminal_size() -> Tuple[int, int]:
        """Get current terminal size (width, height)"""
        try:
            import shutil
            return shutil.get_terminal_size()
        except Exception:
            return (80, 24)
    
    @staticmethod
    def safe_filename(filename: str) -> str:
        """Convert a string to a safe filename"""
        import re
        # Remove invalid characters
        filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
        # Remove control characters
        filename = ''.join(char for char in filename if ord(char) >= 32)
        # Limit length
        if len(filename) > 255:
            name, ext = os.path.splitext(filename)
            filename = name[:255 - len(ext)] + ext
        return filename
    
    @staticmethod
    def calculate_directory_size(directory: str) -> Tuple[int, int, int]:
        """
        Calculate directory size recursively
        
        Returns: (total_size, file_count, directory_count)
        """
        total_size = 0
        file_count = 0
        dir_count = 0
        
        try:
            for root, dirs, files in os.walk(directory):
                dir_count += len(dirs)
                file_count += len(files)
                for file in files:
                    try:
                        filepath = os.path.join(root, file)
                        total_size += os.path.getsize(filepath)
                    except (OSError, PermissionError):
                        continue
        except (OSError, PermissionError):
            pass
        
        return total_size, file_count, dir_count