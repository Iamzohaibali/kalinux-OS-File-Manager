import os
import sys
import json
import shutil
import tempfile
import uuid
from pathlib import Path
from colorama import Fore, Style
from src.core.history_manager import HistoryManager
from src.core.bookmark_manager import BookmarkManager
from src.operations.file_operations import FileOperations
from src.operations.directory_operations import DirectoryOperations
from src.operations.search_operations import SearchOperations
from src.operations.security_operations import SecurityOperations
from src.operations.compression_operations import CompressionOperations
from src.features.metadata_viewer import MetadataViewer
from src.features.file_viewer import FileViewer
from src.features.hex_viewer import HexViewer
from src.features.permissions_manager import PermissionsManager
from src.utils.display import DisplayManager
from src.utils.helpers import Helpers
from src.utils.validators import Validators, PathSanitizer
from src.utils.progress import progress_manager, spinner
from src.config.settings import get_settings_manager, get_setting

class FileManager:
    """Main file manager class"""
    
    def __init__(self, display):
        self.display = display
        self.current_path = os.getcwd()
        self.undo_stack = []
        self.undo_dir = Path(tempfile.mkdtemp(prefix="kfm_undo_"))
        self.max_undos = 20
        self.max_backup_bytes = 50 * 1024 * 1024  # cap per backup
        
        # Load settings
        self.settings_manager = get_settings_manager()
        self.show_hidden = get_setting('show_hidden', False)
        
        # Initialize helpers
        self.helpers = Helpers()
        self.validators = Validators()
        self.path_sanitizer = PathSanitizer()
        
        # Initialize other managers
        self.history_manager = HistoryManager()
        self.bookmark_manager = BookmarkManager()
        self.file_ops = FileOperations(display)
        self.dir_ops = DirectoryOperations(display)
        self.search_ops = SearchOperations(display)
        self.security_ops = SecurityOperations(display)
        self.compression_ops = CompressionOperations(display)
        self.metadata_viewer = MetadataViewer(display)
        self.file_viewer = FileViewer(display)
        self.hex_viewer = HexViewer(display)
        self.perm_manager = PermissionsManager(display)
        
        # Add current path to history
        self.history_manager.add_path(self.current_path)
    
    def run(self):
        """Main application loop"""
        while True:
            self.display.clear_screen()
            self.display_current_location()
            self.list_files()
            self.display_menu()
            choice = input(f"\n{Fore.CYAN}[kfm@{os.path.basename(self.current_path)}]${Style.RESET_ALL} ")
            self.process_choice(choice)
    
    def display_current_location(self):
        """Display current directory with styling"""
        user = os.getenv('USER', 'user')
        hostname = os.uname().nodename.split('.')[0]
        
        print(f"\n{Fore.GREEN}{user}@{hostname}{Style.RESET_ALL}:{Fore.BLUE}{self.current_path}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}━" * 60 + Style.RESET_ALL)
    
    def list_files(self):
        """List files in current directory"""
        try:
            items = os.listdir(self.current_path)
            
            if not self.show_hidden:
                items = [item for item in items if not item.startswith('.')]
            
            # Sort directories first, then files
            dirs = []
            files = []
            
            for item in sorted(items):
                full_path = os.path.join(self.current_path, item)
                if os.path.isdir(full_path):
                    dirs.append(item)
                else:
                    files.append(item)
            
            sorted_items = dirs + files
            
            print(f"{Fore.CYAN}📁 Directories ({len(dirs)}):{Style.RESET_ALL}")
            for directory in dirs:
                full_path = os.path.join(self.current_path, directory)
                stat = os.stat(full_path)
                mod_time = self.display.format_time(stat.st_mtime)
                print(f"  {Fore.BLUE}📁 {directory}{Style.RESET_ALL}")
            
            print(f"\n{Fore.CYAN}📄 Files ({len(files)}):{Style.RESET_ALL}")
            for file in files:
                full_path = os.path.join(self.current_path, file)
                stat = os.stat(full_path)
                size = self.display.format_size(stat.st_size)
                mod_time = self.display.format_time(stat.st_mtime)
                file_type = self.get_file_type(file)
                print(f"  {Fore.GREEN}📄 {file:<30} {size:>10} {file_type:>15} {mod_time}{Style.RESET_ALL}")
                
        except PermissionError:
            print(f"{Fore.RED}[ERROR] Permission denied to list directory{Style.RESET_ALL}")
    
    def get_file_type(self, filename):
        """Get file type based on extension"""
        ext = os.path.splitext(filename)[1].lower()
        type_map = {
            '.py': 'Python Script',
            '.sh': 'Shell Script',
            '.txt': 'Text File',
            '.md': 'Markdown',
            '.json': 'JSON',
            '.xml': 'XML',
            '.html': 'HTML',
            '.css': 'Stylesheet',
            '.js': 'JavaScript',
            '.jpg': 'JPEG Image',
            '.png': 'PNG Image',
            '.pdf': 'PDF Document',
            '.zip': 'ZIP Archive',
            '.tar': 'TAR Archive',
            '.gz': 'GZIP Archive',
            '.deb': 'Debian Package',
            '.exe': 'Executable',
            '.appimage': 'AppImage',
        }
        return type_map.get(ext, 'Unknown')
    
    def display_menu(self):
        """Display main menu options"""
        menu = f"""
{Fore.YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{Style.RESET_ALL}
{Fore.CYAN}📋 COMMANDS:{Style.RESET_ALL}
{Fore.WHITE}  Navigation:{Style.RESET_ALL}
    cd <path>    : Change directory           ls -a    : Toggle hidden files
    ..           : Go to parent directory     history  : Show path history
    bookmarks    : Show bookmarks             undo     : Undo last operation
    
{Fore.WHITE}  File Operations:{Style.RESET_ALL}
    mkdir <name> : Create directory           touch <name> : Create file
    rm <name>    : Delete file                rmdir <name> : Delete directory
    rename <old> <new> : Rename               cp <src> <dest> : Copy
    mv <src> <dest>    : Move                 find <pattern> : Search
    edit <file>  : Simple text editor
    
{Fore.WHITE}  Security Features:{Style.RESET_ALL}
    perm <file>  : View permissions           chmod <file> <mode> : Change permissions
    owner <file> : Show owner & group         hash <file> : Generate hashes
    shred <file> : Secure delete              meta <file> : Show metadata
    
{Fore.WHITE}  Advanced Features:{Style.RESET_ALL}
    view <file>  : View text file             hex <file> : Hex view
    zip <folder> : Compress folder            unzip <file> : Extract archive
    search <term>: Recursive search           duplicates : Find duplicate files
    du/disk      : Show disk usage
    
{Fore.WHITE}  Configuration:{Style.RESET_ALL}
    settings     : Manage settings            info     : Show system info
    
{Fore.WHITE}  System:{Style.RESET_ALL}
    clear        : Clear screen               exit/q    : Quit
{Fore.YELLOW}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━{Style.RESET_ALL}
        """
        print(menu)
    
    def process_choice(self, choice):
        """Process user command"""
        if not choice:
            return
        
        parts = choice.strip().split()
        command = parts[0].lower()
        args = parts[1:]
        
        try:
            if command == 'cd':
                self.change_directory(args)
            elif command == '..':
                self.go_parent()
            elif command == 'ls' and '-a' in args:
                self.toggle_hidden()
            elif command == 'mkdir':
                self.create_directory(args)
            elif command == 'touch':
                self.create_file(args)
            elif command == 'rm':
                self.delete_file(args)
            elif command == 'rmdir':
                self.delete_directory(args)
            elif command == 'rename':
                self.rename_item(args)
            elif command == 'cp':
                self.copy_item(args)
            elif command == 'mv':
                self.move_item(args)
            elif command == 'find':
                self.search_files(args)
            elif command == 'perm':
                self.view_permissions(args)
            elif command == 'chmod':
                self.change_permissions(args)
            elif command == 'owner':
                self.view_owner(args)
            elif command == 'hash':
                self.generate_hashes(args)
            elif command == 'shred':
                self.secure_delete(args)
            elif command == 'meta':
                self.show_metadata(args)
            elif command == 'view':
                self.view_file(args)
            elif command == 'hex':
                self.hex_view(args)
            elif command == 'zip':
                self.compress_folder(args)
            elif command == 'unzip':
                self.extract_archive(args)
            elif command == 'search':
                self.recursive_search(args)
            elif command == 'history':
                self.show_history()
            elif command == 'bookmarks':
                self.manage_bookmarks(args)
            elif command == 'undo':
                self.undo_last()
            elif command == 'settings':
                self.manage_settings(args)  # NEW COMMAND
            elif command == 'info':
                self.show_system_info()  # NEW COMMAND
            elif command == 'duplicates':
                self.show_duplicates(args)
            elif command in ['du', 'disk']:
                self.show_disk_usage(args)
            elif command == 'clear':
                self.display.clear_screen()
            elif command in ['exit', 'q', 'quit']:
                print(f"{Fore.YELLOW}Goodbye!{Style.RESET_ALL}")
                sys.exit(0)
            elif command == 'edit':
                self.edit_file(args)
            else:
                print(f"{Fore.RED}[ERROR] Unknown command: {command}{Style.RESET_ALL}")
                input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
        
        except Exception as e:
            print(f"{Fore.RED}[ERROR] {str(e)}{Style.RESET_ALL}")
            input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def change_directory(self, args):
        """Change current directory"""
        if not args:
            print(f"{Fore.YELLOW}Usage: cd <path>{Style.RESET_ALL}")
            return
        
        path = args[0]
        
        if path == '..':
            self.go_parent()
            return
        
        # Handle special paths
        if path == '~':
            path = os.path.expanduser('~')
        elif path == '-':
            # Go to previous directory from history
            prev = self.history_manager.get_previous()
            if prev:
                path = prev
            else:
                print(f"{Fore.YELLOW}No previous directory in history{Style.RESET_ALL}")
                return
        
        # Resolve path
        if not os.path.isabs(path):
            path = os.path.join(self.current_path, path)
        
        if os.path.exists(path) and os.path.isdir(path):
            self.history_manager.add_path(self.current_path)
            self.current_path = os.path.abspath(path)
            print(f"{Fore.GREEN}Changed to: {self.current_path}{Style.RESET_ALL}")
        else:
            print(f"{Fore.RED}Directory not found: {path}{Style.RESET_ALL}")
    
    def go_parent(self):
        """Go to parent directory"""
        parent = os.path.dirname(self.current_path)
        if parent != self.current_path:  # Prevent infinite loop at root
            self.history_manager.add_path(self.current_path)
            self.current_path = parent
            print(f"{Fore.GREEN}Changed to parent directory{Style.RESET_ALL}")
    
    def toggle_hidden(self):
        """Toggle hidden files display"""
        self.show_hidden = not self.show_hidden
        status = "ON" if self.show_hidden else "OFF"
        print(f"{Fore.GREEN}Hidden files: {status}{Style.RESET_ALL}")
    
    def create_directory(self, args):
        """Create new directory"""
        if not args:
            print(f"{Fore.YELLOW}Usage: mkdir <directory_name>{Style.RESET_ALL}")
            return
        
        dir_name = args[0]
        # Validate filename
        is_valid, error = self.validators.validate_filename(dir_name)
        if not is_valid:
            print(f"{Fore.RED}[ERROR] {error}{Style.RESET_ALL}")
            return
        
        created = self.dir_ops.create_directory(self.current_path, dir_name)
        if created:
            new_path = os.path.join(self.current_path, dir_name)
            self._push_undo({'type': 'create_dir', 'path': new_path})
    
    def create_file(self, args):
        """Create new file"""
        if not args:
            print(f"{Fore.YELLOW}Usage: touch <filename>{Style.RESET_ALL}")
            return
        
        file_name = args[0]
        # Validate filename
        is_valid, error = self.validators.validate_filename(file_name)
        if not is_valid:
            print(f"{Fore.RED}[ERROR] {error}{Style.RESET_ALL}")
            return
        
        created = self.file_ops.create_file(self.current_path, file_name)
        if created:
            file_path = os.path.join(self.current_path, file_name)
            self._push_undo({'type': 'create_file', 'path': file_path})
    
    def delete_file(self, args):
        """Delete file"""
        if not args:
            print(f"{Fore.YELLOW}Usage: rm <filename>{Style.RESET_ALL}")
            return
        
        file_name = args[0]
        
        # Check if safe to delete
        file_path = os.path.join(self.current_path, file_name)
        if get_setting('confirm_deletions', True):
            is_safe, warning, analysis = self.validators.is_safe_to_delete(file_path, force=False)
            if not is_safe:
                print(f"{Fore.RED}[ERROR] {warning}{Style.RESET_ALL}")
                confirm = input(f"{Fore.YELLOW}Force delete anyway? (y/N): {Style.RESET_ALL}")
                if confirm.lower() != 'y':
                    return
        
        backup_path = self._make_backup(file_path)
        deleted = self.file_ops.delete_file(self.current_path, file_name)
        if deleted:
            if backup_path:
                self._push_undo({'type': 'delete_file', 'path': file_path, 'backup': backup_path})
            else:
                print(f"{Fore.YELLOW}[INFO] Undo unavailable for this deletion (no backup).{Style.RESET_ALL}")
        else:
            self._cleanup_backup(backup_path)
        input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def delete_directory(self, args):
        """Delete directory recursively"""
        if not args:
            print(f"{Fore.YELLOW}Usage: rmdir <directory_name>{Style.RESET_ALL}")
            return
        
        dir_name = args[0]
        
        # Check if safe to delete
        dir_path = os.path.join(self.current_path, dir_name)
        if get_setting('confirm_deletions', True):
            is_safe, warning, analysis = self.validators.is_safe_to_delete(dir_path, force=False)
            if not is_safe:
                print(f"{Fore.RED}[ERROR] {warning}{Style.RESET_ALL}")
                confirm = input(f"{Fore.YELLOW}Force delete anyway? (y/N): {Style.RESET_ALL}")
                if confirm.lower() != 'y':
                    return
        
        backup_path = self._make_backup(dir_path)
        deleted = self.dir_ops.delete_directory(self.current_path, dir_name)
        if deleted:
            if backup_path:
                self._push_undo({'type': 'delete_dir', 'path': dir_path, 'backup': backup_path})
            else:
                print(f"{Fore.YELLOW}[INFO] Undo unavailable for this directory deletion (no backup).{Style.RESET_ALL}")
        else:
            self._cleanup_backup(backup_path)
        input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def rename_item(self, args):
        """Rename file or directory"""
        if len(args) < 2:
            print(f"{Fore.YELLOW}Usage: rename <old_name> <new_name>{Style.RESET_ALL}")
            return
        
        old_name, new_name = args[0], args[1]
        
        # Validate new filename
        is_valid, error = self.validators.validate_filename(new_name)
        if not is_valid:
            print(f"{Fore.RED}[ERROR] {error}{Style.RESET_ALL}")
            return
        
        renamed = self.file_ops.rename_item(self.current_path, old_name, new_name)
        if renamed:
            old_path = os.path.join(self.current_path, old_name)
            new_path = os.path.join(self.current_path, new_name)
            self._push_undo({'type': 'rename', 'old_path': old_path, 'new_path': new_path})
    
    def copy_item(self, args):
        """Copy file or directory"""
        if len(args) < 2:
            print(f"{Fore.YELLOW}Usage: cp <source> <destination>{Style.RESET_ALL}")
            return
        
        source, dest = args[0], args[1]
        success, dest_path = self.file_ops.copy_item(self.current_path, source, dest)
        if success:
            target = dest if os.path.isabs(dest) else os.path.join(self.current_path, dest)
            self._push_undo({'type': 'copy', 'target': target})
    
    def move_item(self, args):
        """Move file or directory"""
        if len(args) < 2:
            print(f"{Fore.YELLOW}Usage: mv <source> <destination>{Style.RESET_ALL}")
            return
        
        source, dest = args[0], args[1]
        success, dest_path = self.file_ops.move_item(self.current_path, source, dest)
        if success:
            src_path = os.path.join(self.current_path, source)
            target_path = dest if os.path.isabs(dest) else os.path.join(self.current_path, dest)
            self._push_undo({'type': 'move', 'src': src_path, 'dest': target_path})
    
    def search_files(self, args):
        """Search files by name"""
        if not args:
            print(f"{Fore.YELLOW}Usage: find <pattern>{Style.RESET_ALL}")
            return
        
        pattern = args[0]
        # Validate search pattern
        is_valid, error = self.validators.validate_search_pattern(pattern)
        if not is_valid:
            print(f"{Fore.RED}[ERROR] {error}{Style.RESET_ALL}")
            return
        
        self.search_ops.search_by_name(self.current_path, pattern)
        input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def view_permissions(self, args):
        """View file permissions"""
        if not args:
            print(f"{Fore.YELLOW}Usage: perm <filename>{Style.RESET_ALL}")
            return
        
        file_name = args[0]
        self.perm_manager.view_permissions(self.current_path, file_name)
        input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def change_permissions(self, args):
        """Change file permissions"""
        if len(args) < 2:
            print(f"{Fore.YELLOW}Usage: chmod <filename> <mode>{Style.RESET_ALL}")
            return
        
        file_name, mode = args[0], args[1]
        
        # Validate permission string
        is_valid, error = self.validators.validate_permission_string(mode)
        if not is_valid:
            print(f"{Fore.RED}[ERROR] {error}{Style.RESET_ALL}")
            return
        
        self.perm_manager.change_permissions(self.current_path, file_name, mode)
    
    def view_owner(self, args):
        """View file owner and group"""
        if not args:
            print(f"{Fore.YELLOW}Usage: owner <filename>{Style.RESET_ALL}")
            return
        
        file_name = args[0]
        self.perm_manager.view_owner(self.current_path, file_name)
        input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def generate_hashes(self, args):
        """Generate file hashes"""
        if not args:
            print(f"{Fore.YELLOW}Usage: hash <filename>{Style.RESET_ALL}")
            return
        
        file_name = args[0]
        self.security_ops.generate_hashes(self.current_path, file_name)
        input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def secure_delete(self, args):
        """Securely delete file"""
        if not args:
            print(f"{Fore.YELLOW}Usage: shred <filename>{Style.RESET_ALL}")
            return
        
        file_name = args[0]
        passes = get_setting('secure_delete_passes', 3)
        self.security_ops.secure_delete(self.current_path, file_name, passes)
    
    def show_metadata(self, args):
        """Show file metadata"""
        if not args:
            print(f"{Fore.YELLOW}Usage: meta <filename>{Style.RESET_ALL}")
            return
        
        file_name = args[0]
        self.metadata_viewer.show_metadata(self.current_path, file_name)
        input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def view_file(self, args):
        """View text file content"""
        if not args:
            print(f"{Fore.YELLOW}Usage: view <filename>{Style.RESET_ALL}")
            return
        
        file_name = args[0]
        lines_per_page = get_setting('lines_per_page', 20)
        max_size = get_setting('max_file_size_view', 10 * 1024 * 1024)
        
        file_path = os.path.join(self.current_path, file_name)
        if os.path.getsize(file_path) > max_size:
            print(f"{Fore.YELLOW}[WARNING] File is large ({self.display.format_size(os.path.getsize(file_path))}){Style.RESET_ALL}")
            confirm = input(f"{Fore.YELLOW}Continue? (y/N): {Style.RESET_ALL}")
            if confirm.lower() != 'y':
                return
        
        self.file_viewer.view_text_file(self.current_path, file_name, lines_per_page)
        input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def hex_view(self, args):
        """View file in hex format"""
        if not args:
            print(f"{Fore.YELLOW}Usage: hex <filename>{Style.RESET_ALL}")
            return
        
        file_name = args[0]
        bytes_per_line = get_setting('hex_bytes_per_line', 16)
        self.hex_viewer.view_hex(self.current_path, file_name, bytes_per_line)
        input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def compress_folder(self, args):
        """Compress folder to ZIP"""
        if not args:
            print(f"{Fore.YELLOW}Usage: zip <folder_name>{Style.RESET_ALL}")
            return
        
        folder_name = args[0]
        self.compression_ops.zip_folder(self.current_path, folder_name)
        input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def extract_archive(self, args):
        """Extract ZIP archive"""
        if not args:
            print(f"{Fore.YELLOW}Usage: unzip <filename>{Style.RESET_ALL}")
            return
        
        file_name = args[0]
        self.compression_ops.extract_zip(self.current_path, file_name)
        input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def recursive_search(self, args):
        """Recursive search using os.walk()"""
        if not args:
            print(f"{Fore.YELLOW}Usage: search <pattern>{Style.RESET_ALL}")
            return
        
        pattern = args[0]
        # Validate search pattern
        is_valid, error = self.validators.validate_search_pattern(pattern)
        if not is_valid:
            print(f"{Fore.RED}[ERROR] {error}{Style.RESET_ALL}")
            return
        
        self.search_ops.recursive_search(self.current_path, pattern)
        input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def show_history(self):
        """Show path history"""
        self.history_manager.show_history()
        input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def manage_bookmarks(self, args):
        """Manage bookmarks"""
        if not args:
            self.bookmark_manager.show_bookmarks()
        elif args[0] == 'add':
            if len(args) > 1:
                name = args[1]
                self.bookmark_manager.add_bookmark(name, self.current_path)
            else:
                print(f"{Fore.YELLOW}Usage: bookmarks add <name>{Style.RESET_ALL}")
        elif args[0] == 'remove':
            if len(args) > 1:
                name = args[1]
                self.bookmark_manager.remove_bookmark(name)
            else:
                print(f"{Fore.YELLOW}Usage: bookmarks remove <name>{Style.RESET_ALL}")
        elif args[0] == 'goto':
            if len(args) > 1:
                name = args[1]
                path = self.bookmark_manager.get_bookmark(name)
                if path:
                    self.change_directory([path])
            else:
                print(f"{Fore.YELLOW}Usage: bookmarks goto <name>{Style.RESET_ALL}")
        
        input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def undo_last(self):
        """Undo last operation"""
        if not self.undo_stack:
            print(f"{Fore.YELLOW}[INFO] No operations to undo.{Style.RESET_ALL}")
            input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
            return

        action = self.undo_stack.pop()
        action_type = action.get('type')
        try:
            if action_type == 'create_file':
                target = action['path']
                if os.path.exists(target):
                    os.remove(target)
                    print(f"{Fore.GREEN}Reverted file creation: {os.path.basename(target)}{Style.RESET_ALL}")
                else:
                    print(f"{Fore.YELLOW}[INFO] File already removed: {target}{Style.RESET_ALL}")
            elif action_type == 'create_dir':
                target = action['path']
                if os.path.exists(target):
                    shutil.rmtree(target)
                    print(f"{Fore.GREEN}Reverted directory creation: {os.path.basename(target)}{Style.RESET_ALL}")
                else:
                    print(f"{Fore.YELLOW}[INFO] Directory already removed: {target}{Style.RESET_ALL}")
            elif action_type == 'delete_file':
                backup = action.get('backup')
                restore_path = action.get('path')
                if backup and os.path.exists(backup):
                    os.makedirs(os.path.dirname(restore_path), exist_ok=True)
                    shutil.copy2(backup, restore_path)
                    print(f"{Fore.GREEN}Restored deleted file: {os.path.basename(restore_path)}{Style.RESET_ALL}")
                    self._cleanup_backup(backup)
                else:
                    print(f"{Fore.YELLOW}[INFO] No backup available to restore this file.{Style.RESET_ALL}")
            elif action_type == 'delete_dir':
                backup = action.get('backup')
                restore_path = action.get('path')
                if backup and os.path.exists(backup):
                    if os.path.exists(restore_path):
                        shutil.rmtree(restore_path)
                    shutil.copytree(backup, restore_path)
                    print(f"{Fore.GREEN}Restored deleted directory: {os.path.basename(restore_path)}{Style.RESET_ALL}")
                    self._cleanup_backup(backup)
                else:
                    print(f"{Fore.YELLOW}[INFO] No backup available to restore this directory.{Style.RESET_ALL}")
            elif action_type == 'rename':
                old_path = action['old_path']
                new_path = action['new_path']
                if os.path.exists(new_path):
                    os.rename(new_path, old_path)
                    print(f"{Fore.GREEN}Reverted rename: {os.path.basename(new_path)} → {os.path.basename(old_path)}{Style.RESET_ALL}")
                else:
                    print(f"{Fore.YELLOW}[INFO] Cannot undo rename; target missing: {new_path}{Style.RESET_ALL}")
            elif action_type == 'move':
                src = action['src']
                dest = action['dest']
                if os.path.exists(dest):
                    shutil.move(dest, src)
                    print(f"{Fore.GREEN}Reverted move: {os.path.basename(dest)} → {src}{Style.RESET_ALL}")
                else:
                    print(f"{Fore.YELLOW}[INFO] Cannot undo move; destination missing: {dest}{Style.RESET_ALL}")
            elif action_type == 'copy':
                target = action['target']
                if os.path.isdir(target):
                    shutil.rmtree(target)
                    print(f"{Fore.GREEN}Removed copied directory: {target}{Style.RESET_ALL}")
                elif os.path.isfile(target):
                    os.remove(target)
                    print(f"{Fore.GREEN}Removed copied file: {target}{Style.RESET_ALL}")
                else:
                    print(f"{Fore.YELLOW}[INFO] Copy target already gone: {target}{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}[INFO] Unknown undo action; nothing done.{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to undo operation: {e}{Style.RESET_ALL}")
        input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")

    def _push_undo(self, action):
        """Store undo action with bounded history"""
        self.undo_stack.append(action)
        if len(self.undo_stack) > self.max_undos:
            dropped = self.undo_stack.pop(0)
            if isinstance(dropped, dict) and dropped.get('backup'):
                self._cleanup_backup(dropped['backup'])

    def _make_backup(self, path):
        """Create backup of file/dir for undo when feasible"""
        if not os.path.exists(path):
            return None
        try:
            if os.path.isfile(path):
                size = os.path.getsize(path)
            else:
                size, _, _ = self.helpers.calculate_directory_size(path)
            if size > self.max_backup_bytes:
                print(f"{Fore.YELLOW}[INFO] Skipping undo backup (over {self.display.format_size(self.max_backup_bytes)}): {path}{Style.RESET_ALL}")
                return None
            backup_name = f"{Path(path).name}_{uuid.uuid4().hex}"
            backup_path = self.undo_dir / backup_name
            if os.path.isfile(path):
                shutil.copy2(path, backup_path)
            else:
                shutil.copytree(path, backup_path)
            return backup_path
        except Exception as e:
            print(f"{Fore.YELLOW}[INFO] Could not create undo backup: {e}{Style.RESET_ALL}")
            return None

    def _cleanup_backup(self, backup_path):
        """Remove backup artifacts"""
        if not backup_path:
            return
        try:
            if os.path.isdir(backup_path):
                shutil.rmtree(backup_path, ignore_errors=True)
            elif os.path.isfile(backup_path):
                os.remove(backup_path)
        except Exception:
            pass
    
    def manage_settings(self, args):
        """Manage application settings"""
        if not args:
            self.settings_manager.show_all()
        elif args[0] == 'set' and len(args) >= 3:
            key, value = args[1], args[2]
            # Convert string to appropriate type
            if value.lower() in ['true', 'yes', 'on', '1']:
                value = True
            elif value.lower() in ['false', 'no', 'off', '0']:
                value = False
            elif value.isdigit():
                value = int(value)
            
            # Update local setting if applicable
            if key == 'show_hidden':
                self.show_hidden = value
            
            success = self.settings_manager.set(key, value)
            if success:
                print(f"{Fore.GREEN}✅ Setting updated: {key} = {value}{Style.RESET_ALL}")
        elif args[0] == 'get' and len(args) >= 2:
            key = args[1]
            value = self.settings_manager.get(key)
            print(f"{Fore.CYAN}{key} = {Fore.GREEN}{value}{Style.RESET_ALL}")
        elif args[0] == 'reset':
            confirm = input(f"{Fore.YELLOW}Reset all settings to defaults? (y/N): {Style.RESET_ALL}")
            if confirm.lower() == 'y':
                self.settings_manager.reset_to_defaults()
                # Update local settings
                self.show_hidden = get_setting('show_hidden', False)
        elif args[0] == 'export' and len(args) >= 2:
            self.settings_manager.export_settings(args[1])
        elif args[0] == 'import' and len(args) >= 2:
            confirm = input(f"{Fore.YELLOW}Import settings from {args[1]}? (y/N): {Style.RESET_ALL}")
            if confirm.lower() == 'y':
                self.settings_manager.import_settings(args[1])
                # Update local settings
                self.show_hidden = get_setting('show_hidden', False)
        else:
            print(f"{Fore.YELLOW}Usage:{Style.RESET_ALL}")
            print("  settings                    - Show all settings")
            print("  settings set <key> <value>  - Set a setting")
            print("  settings get <key>          - Get a setting")
            print("  settings reset              - Reset to defaults")
            print("  settings export <path>      - Export settings")
            print("  settings import <path>      - Import settings")
            print(f"\n{Fore.CYAN}Available settings:{Style.RESET_ALL}")
            print("  show_hidden, show_size, show_type, show_date")
            print("  confirm_deletions, confirm_overwrites")
            print("  secure_delete_passes, default_chmod")
            print("  lines_per_page, hex_bytes_per_line")
            print("  enable_progress_bars, progress_bar_width")
            print("  (See 'settings' command for full list)")
        
        input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def show_system_info(self):
        """Show system information"""
        print(f"\n{Fore.CYAN}🖥️  System Information:{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}━" * 50 + Style.RESET_ALL)
        
        # Get system info from helpers
        system_info = self.helpers.get_system_info()
        
        print(f"{Fore.GREEN}System:{Style.RESET_ALL}")
        print(f"  OS: {system_info['system']} {system_info['release']}")
        print(f"  Version: {system_info['version']}")
        print(f"  Machine: {system_info['machine']}")
        print(f"  Processor: {system_info['processor']}")
        print(f"  Python: {system_info['python_version']}")
        
        # Get disk usage
        disk_usage = self.helpers.get_disk_usage(self.current_path)
        if disk_usage:
            print(f"\n{Fore.GREEN}Disk Usage:{Style.RESET_ALL}")
            print(self.helpers.format_disk_usage(disk_usage))
        
        # Get memory info
        try:
            import psutil
            memory = psutil.virtual_memory()
            print(f"\n{Fore.GREEN}Memory:{Style.RESET_ALL}")
            print(f"  Total: {self.display.format_size(memory.total)}")
            print(f"  Used:  {self.display.format_size(memory.used)} ({memory.percent}%)")
            print(f"  Free:  {self.display.format_size(memory.free)}")
        except ImportError:
            pass
        
        # Get current user info
        import getpass
        import pwd
        current_user = getpass.getuser()
        try:
            user_info = pwd.getpwnam(current_user)
            print(f"\n{Fore.GREEN}Current User:{Style.RESET_ALL}")
            print(f"  Username: {current_user}")
            print(f"  UID: {user_info.pw_uid}")
            print(f"  GID: {user_info.pw_gid}")
            print(f"  Home: {user_info.pw_dir}")
        except:
            print(f"\n{Fore.GREEN}Current User:{Style.RESET_ALL}")
            print(f"  Username: {current_user}")
        
        print(f"\n{Fore.GREEN}File Manager Info:{Style.RESET_ALL}")
        print(f"  Current Directory: {self.current_path}")
        print(f"  Show Hidden Files: {'Yes' if self.show_hidden else 'No'}")
        print(f"  History Size: {len(self.history_manager.history)}/{self.history_manager.max_history}")
        print(f"  Bookmarks: {len(self.bookmark_manager.bookmarks)}")
        
        input(f"\n{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def show_duplicates(self, args):
        """Find duplicate files in current directory"""
        print(f"{Fore.CYAN}🔍 Searching for duplicate files...{Style.RESET_ALL}")
        
        with spinner("Scanning files"):
            duplicates = self.helpers.find_duplicate_files(self.current_path)
        
        if not duplicates:
            print(f"{Fore.GREEN}✅ No duplicate files found{Style.RESET_ALL}")
        else:
            print(f"\n{Fore.YELLOW}⚠️  Found {len(duplicates)} groups of duplicate files:{Style.RESET_ALL}")
            for i, group in enumerate(duplicates, 1):
                print(f"\n{Fore.CYAN}Group {i} ({len(group)} files):{Style.RESET_ALL}")
                for filepath in group:
                    rel_path = os.path.relpath(filepath, self.current_path)
                    size = os.path.getsize(filepath)
                    print(f"  {rel_path} ({self.display.format_size(size)})")
        
        input(f"\n{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")
    
    def show_disk_usage(self, args):
        """Show disk usage for current directory"""
        # Calculate directory size
        total_size, file_count, dir_count = self.helpers.calculate_directory_size(self.current_path)
        
        print(f"\n{Fore.CYAN}💾 Disk Usage Analysis:{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}━" * 50 + Style.RESET_ALL)
        print(f"  Directory: {self.current_path}")
        print(f"  Total Size: {self.display.format_size(total_size)}")
        print(f"  Files: {file_count:,}")
        print(f"  Directories: {dir_count:,}")
        
        # Get system disk usage
        disk_usage = self.helpers.get_disk_usage(self.current_path)
        if disk_usage:
            print(f"\n{Fore.GREEN}📊 Partition Usage:{Style.RESET_ALL}")
            print(self.helpers.format_disk_usage(disk_usage))
        
        input(f"\n{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")


    def edit_file(self, args):
        """Simple file editor"""
        if not args:
            print(f"{Fore.YELLOW}Usage: edit <filename>{Style.RESET_ALL}")
            return
        
        file_name = args[0]
        file_path = os.path.join(self.current_path, file_name)
        
        # Read existing content
        content = ""
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r') as f:
                    content = f.read()
            except:
                content = ""
        
        print(f"\n{Fore.CYAN}📝 Editing: {file_name}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}━" * 60 + Style.RESET_ALL)
        print(f"{Fore.GREEN}Current content (leave empty to keep):{Style.RESET_ALL}")
        print(content)
        print(f"{Fore.YELLOW}━" * 60 + Style.RESET_ALL)
        print(f"{Fore.CYAN}Enter new content (type 'END' on a new line to finish):{Style.RESET_ALL}")
        
        # Get new content
        new_lines = []
        while True:
            try:
                line = input()
                if line.upper() == 'END':
                    break
                new_lines.append(line)
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}Edit cancelled.{Style.RESET_ALL}")
                return
        
        if new_lines:  # Only update if user entered something
            new_content = "\n".join(new_lines)
            try:
                with open(file_path, 'w') as f:
                    f.write(new_content)
                print(f"{Fore.GREEN}✅ File saved: {file_name}{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.RED}[ERROR] Failed to save: {e}{Style.RESET_ALL}")
        else:
            print(f"{Fore.YELLOW}No changes made.{Style.RESET_ALL}")
        
        input(f"\n{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")