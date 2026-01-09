import os
import stat
import pwd
import grp
import time
from pathlib import Path
from colorama import Fore, Style

class MetadataViewer:
    """Display file metadata"""
    
    def __init__(self, display):
        self.display = display
    
    def show_metadata(self, current_path, filename):
        """Show comprehensive file metadata"""
        file_path = os.path.join(current_path, filename)
        
        if not os.path.exists(file_path):
            print(f"{Fore.RED}[ERROR] File not found: {filename}{Style.RESET_ALL}")
            return
        
        try:
            stat_info = os.stat(file_path)
            
            print(f"\n{Fore.CYAN}📊 Metadata for: {filename}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}━" * 50 + Style.RESET_ALL)
            
            # Basic info
            print(f"{Fore.GREEN}📁 Location:{Style.RESET_ALL}")
            print(f"  Full Path: {file_path}")
            print(f"  Type: {'Directory' if os.path.isdir(file_path) else 'File'}")
            
            # Size information
            print(f"\n{Fore.GREEN}📏 Size:{Style.RESET_ALL}")
            size = stat_info.st_size
            print(f"  Bytes: {size:,}")
            print(f"  Human Readable: {self.display.format_size(size)}")
            
            if os.path.isdir(file_path):
                # Count directory contents
                file_count = 0
                dir_count = 0
                dir_size = 0
                
                for root, dirs, files in os.walk(file_path):
                    dir_count += len(dirs)
                    file_count += len(files)
                    for file in files:
                        try:
                            dir_size += os.path.getsize(os.path.join(root, file))
                        except:
                            pass
                
                print(f"  Contents: {file_count} files, {dir_count} directories")
                print(f"  Total size (recursive): {self.display.format_size(dir_size)}")
            
            # Time information
            print(f"\n{Fore.GREEN}🕒 Time Information:{Style.RESET_ALL}")
            print(f"  Created: {self.display.format_time(stat_info.st_ctime)}")
            print(f"  Modified: {self.display.format_time(stat_info.st_mtime)}")
            print(f"  Accessed: {self.display.format_time(stat_info.st_atime)}")
            
            # Permission information
            print(f"\n{Fore.GREEN}🔒 Permissions:{Style.RESET_ALL}")
            mode = stat_info.st_mode
            
            # Octal permissions
            print(f"  Octal: {oct(mode & 0o777)}")
            
            # Symbolic permissions
            perms = stat.filemode(mode)
            print(f"  Symbolic: {perms}")
            
            # Detailed permission breakdown
            print(f"  Owner: {self._get_permission_string(mode, stat.S_IRUSR, stat.S_IWUSR, stat.S_IXUSR)}")
            print(f"  Group: {self._get_permission_string(mode, stat.S_IRGRP, stat.S_IWGRP, stat.S_IXGRP)}")
            print(f"  Others: {self._get_permission_string(mode, stat.S_IROTH, stat.S_IWOTH, stat.S_IXOTH)}")
            
            # Ownership
            print(f"\n{Fore.GREEN}👤 Ownership:{Style.RESET_ALL}")
            try:
                owner = pwd.getpwuid(stat_info.st_uid).pw_name
                group = grp.getgrgid(stat_info.st_gid).gr_name
                print(f"  Owner: {owner} (UID: {stat_info.st_uid})")
                print(f"  Group: {group} (GID: {stat_info.st_gid})")
            except:
                print(f"  Owner: UID {stat_info.st_uid}")
                print(f"  Group: GID {stat_info.st_gid}")
            
            # Inode information
            print(f"\n{Fore.GREEN}🔢 Inode Information:{Style.RESET_ALL}")
            print(f"  Inode: {stat_info.st_ino}")
            print(f"  Device: {stat_info.st_dev}")
            print(f"  Links: {stat_info.st_nlink}")
            
            # File type specific info
            print(f"\n{Fore.GREEN}📄 File Type Details:{Style.RESET_ALL}")
            if stat.S_ISREG(mode):
                print("  Type: Regular file")
            elif stat.S_ISDIR(mode):
                print("  Type: Directory")
            elif stat.S_ISLNK(mode):
                print("  Type: Symbolic link")
                try:
                    target = os.readlink(file_path)
                    print(f"  Target: {target}")
                except:
                    print("  Target: (unreadable)")
            elif stat.S_ISCHR(mode):
                print("  Type: Character device")
            elif stat.S_ISBLK(mode):
                print("  Type: Block device")
            elif stat.S_ISFIFO(mode):
                print("  Type: FIFO/pipe")
            elif stat.S_ISSOCK(mode):
                print("  Type: Socket")
            
            # Additional info
            print(f"\n{Fore.GREEN}🔧 Additional Information:{Style.RESET_ALL}")
            print(f"  Block Size: {stat_info.st_blksize}")
            print(f"  Blocks: {stat_info.st_blocks}")
            
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to get metadata: {e}{Style.RESET_ALL}")
    
    def _get_permission_string(self, mode, read_bit, write_bit, execute_bit):
        """Get permission string for a specific user class"""
        read = 'r' if mode & read_bit else '-'
        write = 'w' if mode & write_bit else '-'
        execute = 'x' if mode & execute_bit else '-'
        return f"{read}{write}{execute}"