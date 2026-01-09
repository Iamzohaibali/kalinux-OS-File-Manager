import os
import json
from pathlib import Path
from collections import deque
from colorama import Fore, Style

class HistoryManager:
    """Manage path history"""
    
    def __init__(self, max_history=50):
        self.max_history = max_history
        self.history = deque(maxlen=max_history)
        self.history_file = Path("data/history.json")
        self.load_history()
    
    def add_path(self, path):
        """Add path to history"""
        path = os.path.abspath(path)
        if self.history and self.history[-1] == path:
            return
        self.history.append(path)
        self.save_history()
    
    def get_previous(self):
        """Get previous path from history"""
        if len(self.history) > 1:
            return self.history[-2]
        return None
    
    def show_history(self):
        """Display history"""
        if not self.history:
            print(f"{Fore.YELLOW}No history available{Style.RESET_ALL}")
            return
        
        print(f"\n{Fore.CYAN}📜 Path History:{Style.RESET_ALL}")
        for i, path in enumerate(reversed(self.history), 1):
            print(f"  {Fore.WHITE}{i:3}. {path}{Style.RESET_ALL}")
    
    def save_history(self):
        """Save history to file"""
        try:
            self.history_file.parent.mkdir(parents=True, exist_ok=True)
            with open(self.history_file, 'w') as f:
                json.dump(list(self.history), f)
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to save history: {e}{Style.RESET_ALL}")
    
    def load_history(self):
        """Load history from file"""
        try:
            if self.history_file.exists():
                with open(self.history_file, 'r') as f:
                    history_list = json.load(f)
                    self.history.extend(history_list[-self.max_history:])
        except Exception as e:
            print(f"{Fore.YELLOW}[WARNING] Could not load history: {e}{Style.RESET_ALL}")