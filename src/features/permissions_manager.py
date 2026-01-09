import os
import stat
import pwd
import grp
from colorama import Fore, Style

class PermissionsManager:
    """Manage file permissions"""
    
    def __init__(self, display):
        self.display = display
    
    def view_permissions(self, current_path, filename):
        """View detailed file permissions"""
        file_path = os.path.join(current_path, filename)
        
        if not os.path.exists(file_path):
            print(f"{Fore.RED}[ERROR] File not found: {filename}{Style.RESET_ALL}")
            return
        
        try:
            stat_info = os.stat(file_path)
            mode = stat_info.st_mode
            
            print(f"\n{Fore.CYAN}🔒 Permissions for: {filename}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}━" * 50 + Style.RESET_ALL)
            
            # Get symbolic permissions
            perms = stat.filemode(mode)
            print(f"  Symbolic: {perms}")
            
            # Get octal permissions
            octal_perms = oct(mode & 0o777)[2:]
            print(f"  Octal: {octal_perms}")
            
            # Detailed breakdown
            print(f"\n{Fore.GREEN}🔍 Detailed Breakdown:{Style.RESET_ALL}")
            
            # File type
            file_type = self._get_file_type(mode)
            print(f"  File Type: {file_type}")
            
            # Owner permissions
            print(f"\n{Fore.GREEN}👤 Owner Permissions:{Style.RESET_ALL}")
            print(f"  Read:    {'✓' if mode & stat.S_IRUSR else '✗'}")
            print(f"  Write:   {'✓' if mode & stat.S_IWUSR else '✗'}")
            print(f"  Execute: {'✓' if mode & stat.S_IXUSR else '✗'}")
            
            # Group permissions
            print(f"\n{Fore.GREEN}👥 Group Permissions:{Style.RESET_ALL}")
            print(f"  Read:    {'✓' if mode & stat.S_IRGRP else '✗'}")
            print(f"  Write:   {'✓' if mode & stat.S_IWGRP else '✗'}")
            print(f"  Execute: {'✓' if mode & stat.S_IXGRP else '✗'}")
            
            # Others permissions
            print(f"\n{Fore.GREEN}🌍 Others Permissions:{Style.RESET_ALL}")
            print(f"  Read:    {'✓' if mode & stat.S_IROTH else '✗'}")
            print(f"  Write:   {'✓' if mode & stat.S_IWOTH else '✗'}")
            print(f"  Execute: {'✓' if mode & stat.S_IXOTH else '✗'}")
            
            # Special permissions
            print(f"\n{Fore.GREEN}⚡ Special Permissions:{Style.RESET_ALL}")
            print(f"  Set UID: {'✓' if mode & stat.S_ISUID else '✗'}")
            print(f"  Set GID: {'✓' if mode & stat.S_ISGID else '✗'}")
            print(f"  Sticky:  {'✓' if mode & stat.S_ISVTX else '✗'}")
            
            # Common permission examples
            print(f"\n{Fore.GREEN}📋 Common Permission Examples:{Style.RESET_ALL}")
            print(f"  755 (rwxr-xr-x): Owner full, others read/execute")
            print(f"  644 (rw-r--r--): Owner read/write, others read")
            print(f"  777 (rwxrwxrwx): Everyone full access")
            print(f"  700 (rwx------): Owner only")
            
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to view permissions: {e}{Style.RESET_ALL}")
    
    def change_permissions(self, current_path, filename, mode_str):
        """Change file permissions"""
        file_path = os.path.join(current_path, filename)
        
        if not os.path.exists(file_path):
            print(f"{Fore.RED}[ERROR] File not found: {filename}{Style.RESET_ALL}")
            return
        
        try:
            # Convert mode string to octal
            if mode_str.isdigit():
                # Octal mode
                mode = int(mode_str, 8)
            elif mode_str.startswith('+') or mode_str.startswith('-'):
                # Symbolic mode (e.g., +x, -w, u+x)
                # This is simplified - for full symbolic mode support, more parsing is needed
                current_mode = os.stat(file_path).st_mode
                
                if mode_str == '+x':
                    mode = current_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH
                elif mode_str == '-x':
                    mode = current_mode & ~(stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
                elif mode_str == '+w':
                    mode = current_mode | stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH
                elif mode_str == '-w':
                    mode = current_mode & ~(stat.S_IWUSR | stat.S_IWGRP | stat.S_IWOTH)
                elif mode_str == '+r':
                    mode = current_mode | stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH
                elif mode_str == '-r':
                    mode = current_mode & ~(stat.S_IRUSR | stat.S_IRGRP | stat.S_IROTH)
                else:
                    print(f"{Fore.RED}[ERROR] Unsupported symbolic mode. Use octal (e.g., 755){Style.RESET_ALL}")
                    return
            else:
                print(f"{Fore.RED}[ERROR] Invalid mode format. Use octal (e.g., 755) or symbolic (e.g., +x){Style.RESET_ALL}")
                return
            
            # Get current permissions
            current_mode = os.stat(file_path).st_mode
            current_octal = oct(current_mode & 0o777)[2:]
            
            # Apply new permissions
            os.chmod(file_path, mode)
            
            # Get new permissions
            new_mode = os.stat(file_path).st_mode
            new_octal = oct(new_mode & 0o777)[2:]
            new_symbolic = stat.filemode(new_mode)
            
            print(f"\n{Fore.GREEN}✅ Permissions changed:{Style.RESET_ALL}")
            print(f"  File: {filename}")
            print(f"  From: {current_octal} ({stat.filemode(current_mode)})")
            print(f"  To:   {new_octal} ({new_symbolic})")
            
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to change permissions: {e}{Style.RESET_ALL}")
    
    def view_owner(self, current_path, filename):
        """View file owner and group information"""
        file_path = os.path.join(current_path, filename)
        
        if not os.path.exists(file_path):
            print(f"{Fore.RED}[ERROR] File not found: {filename}{Style.RESET_ALL}")
            return
        
        try:
            stat_info = os.stat(file_path)
            
            print(f"\n{Fore.CYAN}👤 Ownership for: {filename}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}━" * 50 + Style.RESET_ALL)
            
            # Get user and group info
            uid = stat_info.st_uid
            gid = stat_info.st_gid
            
            try:
                user_info = pwd.getpwuid(uid)
                group_info = grp.getgrgid(gid) # type: ignore
                
                print(f"{Fore.GREEN}User (Owner):{Style.RESET_ALL}")
                print(f"  Username: {user_info.pw_name}")
                print(f"  UID: {uid}")
                print(f"  Home: {user_info.pw_dir}")
                print(f"  Shell: {user_info.pw_shell}")
                
                print(f"\n{Fore.GREEN}Group:{Style.RESET_ALL}")
                print(f"  Group Name: {group_info.gr_name}")
                print(f"  GID: {gid}")
                
                # Get group members
                members = group_info.gr_mem
                if members:
                    print(f"  Members: {', '.join(members)}")
                else:
                    print(f"  Members: (none)")
                
            except KeyError:
                print(f"  UID: {uid}")
                print(f"  GID: {gid}")
                print(f"{Fore.YELLOW}[INFO] User/group names not found in system databases{Style.RESET_ALL}")
            
            # Show effective permissions for current user
            print(f"\n{Fore.GREEN}🔍 Effective Permissions for current user:{Style.RESET_ALL}")
            mode = stat_info.st_mode
            
            # Check if current user is owner
            import getpass
            current_user = getpass.getuser()
            try:
                file_owner = pwd.getpwuid(uid).pw_name
                is_owner = current_user == file_owner
            except:
                is_owner = False
            
            if is_owner:
                print(f"  You are the owner of this file")
                can_read = bool(mode & stat.S_IRUSR)
                can_write = bool(mode & stat.S_IWUSR)
                can_execute = bool(mode & stat.S_IXUSR)
            else:
                # Check group membership
                import grp
                current_user_groups = [g.gr_name for g in grp.getgrall() if current_user in g.gr_mem]
                try:
                    file_group = grp.getgrgid(gid).gr_name
                    in_group = file_group in current_user_groups
                except:
                    in_group = False
                
                if in_group:
                    print(f"  You are in the file's group ({file_group})")
                    can_read = bool(mode & stat.S_IRGRP)
                    can_write = bool(mode & stat.S_IWGRP)
                    can_execute = bool(mode & stat.S_IXGRP)
                else:
                    print(f"  You are neither owner nor in group")
                    can_read = bool(mode & stat.S_IROTH)
                    can_write = bool(mode & stat.S_IWOTH)
                    can_execute = bool(mode & stat.S_IXOTH)
            
            print(f"  Can read:    {'✓' if can_read else '✗'}")
            print(f"  Can write:   {'✓' if can_write else '✗'}")
            print(f"  Can execute: {'✓' if can_execute else '✗'}")
            
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to view owner info: {e}{Style.RESET_ALL}")
    
    def _get_file_type(self, mode):
        """Get human-readable file type from mode"""
        if stat.S_ISREG(mode):
            return "Regular file"
        elif stat.S_ISDIR(mode):
            return "Directory"
        elif stat.S_ISLNK(mode):
            return "Symbolic link"
        elif stat.S_ISCHR(mode):
            return "Character device"
        elif stat.S_ISBLK(mode):
            return "Block device"
        elif stat.S_ISFIFO(mode):
            return "FIFO (named pipe)"
        elif stat.S_ISSOCK(mode):
            return "Socket"
        else:
            return "Unknown"