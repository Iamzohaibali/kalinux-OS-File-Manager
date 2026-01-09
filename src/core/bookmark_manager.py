import json
from pathlib import Path
from colorama import Fore, Style

class BookmarkManager:
    """Manage directory bookmarks"""
    
    def __init__(self):
        self.bookmarks_file = Path("data/bookmarks.json")
        self.bookmarks = {}
        self.load_bookmarks()
    
    def add_bookmark(self, name, path):
        """Add a bookmark"""
        self.bookmarks[name] = path
        self.save_bookmarks()
        print(f"{Fore.GREEN}Bookmark '{name}' added for: {path}{Style.RESET_ALL}")
    
    def remove_bookmark(self, name):
        """Remove a bookmark"""
        if name in self.bookmarks:
            del self.bookmarks[name]
            self.save_bookmarks()
            print(f"{Fore.GREEN}Bookmark '{name}' removed{Style.RESET_ALL}")
        else:
            print(f"{Fore.RED}Bookmark '{name}' not found{Style.RESET_ALL}")
    
    def get_bookmark(self, name):
        """Get bookmark path"""
        return self.bookmarks.get(name)
    
    def show_bookmarks(self):
        """Display all bookmarks"""
        if not self.bookmarks:
            print(f"{Fore.YELLOW}No bookmarks saved{Style.RESET_ALL}")
            return
        
        print(f"\n{Fore.CYAN}🔖 Bookmarks:{Style.RESET_ALL}")
        for name, path in self.bookmarks.items():
            print(f"  {Fore.GREEN}{name:<15}{Style.RESET_ALL} → {Fore.BLUE}{path}{Style.RESET_ALL}")
    
    def save_bookmarks(self):
        """Save bookmarks to file"""
        try:
            self.bookmarks_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.bookmarks_file, 'w') as f:
                json.dump(self.bookmarks, f, indent=2)
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to save bookmarks: {e}{Style.RESET_ALL}")
    
    def load_bookmarks(self):
        """Load bookmarks from file"""
        try:
            if self.bookmarks_file.exists():
                with open(self.bookmarks_file, 'r') as f:
                    self.bookmarks = json.load(f)
        except Exception as e:
            print(f"{Fore.YELLOW}[WARNING] Could not load bookmarks: {e}{Style.RESET_ALL}")