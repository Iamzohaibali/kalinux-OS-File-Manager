"""
Color configuration for the file manager
"""

from colorama import Fore, Back, Style

class Colors:
    """Color definitions for consistent styling"""
    
    # File types
    DIRECTORY = Fore.BLUE
    EXECUTABLE = Fore.GREEN
    SYMLINK = Fore.CYAN
    SOCKET = Fore.MAGENTA
    PIPE = Fore.YELLOW
    DEVICE = Fore.RED
    REGULAR_FILE = Fore.WHITE
    
    # Status
    SUCCESS = Fore.GREEN
    ERROR = Fore.RED
    WARNING = Fore.YELLOW
    INFO = Fore.CYAN
    
    # UI Elements
    HEADER = Fore.CYAN + Style.BRIGHT
    PROMPT = Fore.YELLOW
    HIGHLIGHT = Fore.WHITE + Style.BRIGHT
    
    # Permissions
    PERM_READ = Fore.GREEN
    PERM_WRITE = Fore.YELLOW
    PERM_EXECUTE = Fore.RED
    PERM_NONE = Fore.WHITE + Style.DIM
    
    # File sizes
    SIZE_SMALL = Fore.GREEN
    SIZE_MEDIUM = Fore.YELLOW
    SIZE_LARGE = Fore.RED
    SIZE_HUGE = Fore.MAGENTA
    
    def get_size_color(self, size_bytes):
        """Get color based on file size"""
        if size_bytes < 1024:  # < 1KB
            return self.SIZE_SMALL
        elif size_bytes < 1024 * 1024:  # < 1MB
            return self.SIZE_MEDIUM
        elif size_bytes < 1024 * 1024 * 100:  # < 100MB
            return self.SIZE_LARGE
        else:  # >= 100MB
            return self.SIZE_HUGE