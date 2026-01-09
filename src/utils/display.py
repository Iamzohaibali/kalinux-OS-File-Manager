import os
import sys
import time
from datetime import datetime
from colorama import Fore, Style, init

# Initialize colorama
init(autoreset=True)

class DisplayManager:
    """Handle display and formatting utilities"""
    
    def __init__(self):
        self.terminal_width = self.get_terminal_width()
    
    def get_terminal_width(self):
        """Get terminal width for formatting"""
        try:
            return os.get_terminal_size().columns
        except:
            return 80
    
    def clear_screen(self):
        """Clear terminal screen"""
        os.system('clear' if os.name != 'nt' else 'cls')
    
    def format_size(self, size_bytes):
        """Format file size to human readable format"""
        if size_bytes == 0:
            return "0 B"
        
        size_names = ("B", "KB", "MB", "GB", "TB", "PB", "EB", "ZB", "YB")
        i = 0
        while size_bytes >= 1024 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1
        
        return f"{size_bytes:.2f} {size_names[i]}"
    
    def format_time(self, timestamp):
        """Format timestamp to readable date"""
        return datetime.fromtimestamp(timestamp).strftime('%Y-%m-%d %H:%M:%S')
    
    def print_header(self, text, color=Fore.CYAN):
        """Print a formatted header"""
        print(f"\n{color}{'━' * 60}{Style.RESET_ALL}")
        print(f"{color}  {text}{Style.RESET_ALL}")
        print(f"{color}{'━' * 60}{Style.RESET_ALL}")
    
    def print_success(self, text):
        """Print success message"""
        print(f"{Fore.GREEN}✅ {text}{Style.RESET_ALL}")
    
    def print_error(self, text):
        """Print error message"""
        print(f"{Fore.RED}❌ {text}{Style.RESET_ALL}")
    
    def print_warning(self, text):
        """Print warning message"""
        print(f"{Fore.YELLOW}⚠️  {text}{Style.RESET_ALL}")
    
    def print_info(self, text):
        """Print info message"""
        print(f"{Fore.CYAN}ℹ️  {text}{Style.RESET_ALL}")
    
    def create_progress_bar(self, current, total, width=40, desc=""):
        """Create a text-based progress bar"""
        percent = current / total if total > 0 else 0
        filled_width = int(width * percent)
        
        bar = f"{Fore.GREEN}█" * filled_width + f"{Fore.WHITE}░" * (width - filled_width)
        percentage = f"{percent*100:.1f}%"
        
        if desc:
            return f"{desc}: [{bar}] {percentage} ({current}/{total})"
        else:
            return f"[{bar}] {percentage}"
    
    def print_table(self, headers, data, column_widths=None):
        """Print data in table format"""
        if not data:
            print(f"{Fore.YELLOW}No data to display{Style.RESET_ALL}")
            return
        
        # Determine column widths
        if not column_widths:
            column_widths = []
            for i in range(len(headers)):
                max_len = len(str(headers[i]))
                for row in data:
                    max_len = max(max_len, len(str(row[i] if i < len(row) else "")))
                column_widths.append(max_len + 2)
        
        # Print header
        header_line = ""
        separator = ""
        for i, header in enumerate(headers):
            width = column_widths[i]
            header_line += f"{Fore.CYAN}{header:<{width}}{Style.RESET_ALL}"
            separator += f"{Fore.YELLOW}{'─' * width}{Style.RESET_ALL}"
        
        print(header_line)
        print(separator)
        
        # Print data
        for row in data:
            row_line = ""
            for i, cell in enumerate(row):
                width = column_widths[i]
                
                # Color code based on content type
                if i == 0 and isinstance(cell, str):
                    if cell.lower().endswith(('.py', '.sh', '.bash')):
                        row_line += f"{Fore.GREEN}{str(cell):<{width}}{Style.RESET_ALL}"
                    elif cell.lower().endswith(('.txt', '.md', '.json', '.xml')):
                        row_line += f"{Fore.BLUE}{str(cell):<{width}}{Style.RESET_ALL}"
                    elif os.path.isdir(cell) if os.path.exists(cell) else cell.endswith('/'):
                        row_line += f"{Fore.CYAN}{str(cell):<{width}}{Style.RESET_ALL}"
                    else:
                        row_line += f"{Fore.WHITE}{str(cell):<{width}}{Style.RESET_ALL}"
                else:
                    row_line += f"{Fore.WHITE}{str(cell):<{width}}{Style.RESET_ALL}"
            
            print(row_line)