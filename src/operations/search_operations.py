import os
import fnmatch
from pathlib import Path
from colorama import Fore, Style

class SearchOperations:
    """Handle search operations"""
    
    def __init__(self, display):
        self.display = display
    
    def search_by_name(self, current_path, pattern):
        """Search files by name in current directory"""
        print(f"\n{Fore.CYAN}🔍 Searching for '{pattern}' in {current_path}:{Style.RESET_ALL}")
        
        matches = []
        try:
            items = os.listdir(current_path)
            for item in items:
                if fnmatch.fnmatch(item, f'*{pattern}*'):
                    matches.append(item)
            
            if matches:
                for match in matches:
                    full_path = os.path.join(current_path, match)
                    if os.path.isdir(full_path):
                        print(f"  {Fore.BLUE}📁 {match}{Style.RESET_ALL}")
                    else:
                        size = os.path.getsize(full_path)
                        size_str = self.display.format_size(size)
                        print(f"  {Fore.GREEN}📄 {match:<30} {size_str:>10}{Style.RESET_ALL}")
                print(f"\n{Fore.GREEN}Found {len(matches)} matches{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}No matches found{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Search failed: {e}{Style.RESET_ALL}")
    
    def recursive_search(self, current_path, pattern):
        """Recursive search using os.walk()"""
        print(f"\n{Fore.CYAN}🔍 Recursive search for '{pattern}' starting from {current_path}:{Style.RESET_ALL}")
        
        matches = []
        try:
            for root, dirs, files in os.walk(current_path):
                # Search in directories
                for dir_name in dirs:
                    if fnmatch.fnmatch(dir_name, f'*{pattern}*'):
                        full_path = os.path.join(root, dir_name)
                        matches.append(('DIR', full_path))
                
                # Search in files
                for file_name in files:
                    if fnmatch.fnmatch(file_name, f'*{pattern}*'):
                        full_path = os.path.join(root, file_name)
                        matches.append(('FILE', full_path))
            
            if matches:
                for i, (item_type, path) in enumerate(matches[:50], 1):  # Limit to 50 results
                    rel_path = os.path.relpath(path, current_path)
                    if item_type == 'DIR':
                        print(f"  {i:3}. {Fore.BLUE}📁 {rel_path}{Style.RESET_ALL}")
                    else:
                        size = os.path.getsize(path)
                        size_str = self.display.format_size(size)
                        print(f"  {i:3}. {Fore.GREEN}📄 {rel_path:<40} {size_str:>10}{Style.RESET_ALL}")
                
                if len(matches) > 50:
                    print(f"\n{Fore.YELLOW}[INFO] Showing first 50 of {len(matches)} results{Style.RESET_ALL}")
                print(f"\n{Fore.GREEN}Found {len(matches)} matches{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}No matches found{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Recursive search failed: {e}{Style.RESET_ALL}")