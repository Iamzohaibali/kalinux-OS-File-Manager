"""
Configuration settings for the file manager
"""

import os
import json
from pathlib import Path
from typing import Dict, Any, Optional
from dataclasses import dataclass, field, asdict
from colorama import Fore, Style

@dataclass
class Settings:
    """Application settings"""
    
    # Display settings
    show_hidden: bool = False
    show_size: bool = True
    show_type: bool = True
    show_date: bool = True
    show_permissions: bool = True
    color_mode: str = "auto"  # "auto", "always", "never"
    
    # Behavior settings
    confirm_deletions: bool = True
    confirm_overwrites: bool = True
    secure_delete_passes: int = 3
    default_chmod: str = "644"  # Default permissions for new files
    default_dir_chmod: str = "755"  # Default permissions for new directories
    
    # Search settings
    search_case_sensitive: bool = False
    search_recursive_depth: int = -1  # -1 for unlimited
    max_search_results: int = 100
    
    # Viewer settings
    lines_per_page: int = 20
    hex_bytes_per_line: int = 16
    max_file_size_view: int = 10 * 1024 * 1024  # 10MB
    
    # History settings
    max_history_size: int = 50
    max_bookmarks: int = 20
    
    # Performance settings
    enable_progress_bars: bool = True
    progress_bar_width: int = 40
    copy_buffer_size: int = 1024 * 1024  # 1MB
    
    # Security settings
    allow_system_operations: bool = False
    allow_root_operations: bool = False
    safe_mode: bool = True
    
    # UI settings
    prompt_string: str = "[kfm]$ "
    show_banner: bool = True
    auto_complete: bool = True
    
    # Feature toggles
    enable_hex_viewer: bool = True
    enable_hash_generation: bool = True
    enable_secure_delete: bool = True
    enable_compression: bool = True
    enable_metadata_view: bool = True
    
    # Custom colors
    colors: Dict[str, str] = field(default_factory=lambda: {
        "directory": Fore.BLUE,
        "executable": Fore.GREEN,
        "symlink": Fore.CYAN,
        "regular_file": Fore.WHITE,
        "success": Fore.GREEN,
        "error": Fore.RED,
        "warning": Fore.YELLOW,
        "info": Fore.CYAN,
        "header": Fore.CYAN + Style.BRIGHT,
    })
    
    # File type colors
    file_type_colors: Dict[str, str] = field(default_factory=lambda: {
        ".py": Fore.GREEN,
        ".sh": Fore.GREEN,
        ".txt": Fore.WHITE,
        ".md": Fore.BLUE,
        ".json": Fore.YELLOW,
        ".xml": Fore.YELLOW,
        ".html": Fore.MAGENTA,
        ".css": Fore.BLUE,
        ".js": Fore.YELLOW,
        ".jpg": Fore.CYAN,
        ".png": Fore.CYAN,
        ".pdf": Fore.RED,
        ".zip": Fore.YELLOW,
        ".tar": Fore.YELLOW,
        ".gz": Fore.YELLOW,
        ".deb": Fore.MAGENTA,
    })

class SettingsManager:
    """Manage application settings"""
    
    def __init__(self, config_dir: Optional[str] = None):
        """
        Initialize settings manager
        
        Args:
            config_dir: Directory to store configuration files
                       (default: ~/.config/kali-file-manager/)
        """
        if config_dir is None:
            home = Path.home()
            self.config_dir = home / ".config" / "kali-file-manager"
        else:
            self.config_dir = Path(config_dir)
        
        self.config_file = self.config_dir / "settings.json"
        self.settings = Settings()
        
        # Ensure config directory exists
        self.config_dir.mkdir(parents=True, exist_ok=True)
        
        # Load settings
        self.load()
    
    def load(self) -> None:
        """Load settings from config file"""
        try:
            if self.config_file.exists():
                with open(self.config_file, 'r') as f:
                    data = json.load(f)
                
                # Update settings from loaded data
                for key, value in data.items():
                    if hasattr(self.settings, key):
                        setattr(self.settings, key, value)
                
                print(f"{Fore.GREEN}✅ Settings loaded from {self.config_file}{Style.RESET_ALL}")
            else:
                print(f"{Fore.YELLOW}⚠️  No settings file found, using defaults{Style.RESET_ALL}")
                self.save()  # Create default settings file
        except Exception as e:
            print(f"{Fore.RED}❌ Error loading settings: {e}{Style.RESET_ALL}")
    
    def save(self) -> bool:
        """Save settings to config file"""
        try:
            # Convert settings to dictionary
            data = asdict(self.settings)
            
            # Write to file
            with open(self.config_file, 'w') as f:
                json.dump(data, f, indent=2)
            
            print(f"{Fore.GREEN}✅ Settings saved to {self.config_file}{Style.RESET_ALL}")
            return True
        except Exception as e:
            print(f"{Fore.RED}❌ Error saving settings: {e}{Style.RESET_ALL}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """Get a setting value"""
        return getattr(self.settings, key, default)
    
    def set(self, key: str, value: Any) -> bool:
        """Set a setting value"""
        if hasattr(self.settings, key):
            setattr(self.settings, key, value)
            self.save()
            return True
        return False
    
    def reset_to_defaults(self) -> None:
        """Reset all settings to defaults"""
        self.settings = Settings()
        self.save()
        print(f"{Fore.GREEN}✅ Settings reset to defaults{Style.RESET_ALL}")
    
    def show_all(self) -> None:
        """Display all current settings"""
        print(f"\n{Fore.CYAN}⚙️  Current Settings:{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}━" * 50 + Style.RESET_ALL)
        
        data = asdict(self.settings)
        
        # Group settings by category
        categories = {
            "Display": ["show_hidden", "show_size", "show_type", "show_date", 
                       "show_permissions", "color_mode"],
            "Behavior": ["confirm_deletions", "confirm_overwrites", 
                        "secure_delete_passes", "default_chmod", "default_dir_chmod"],
            "Search": ["search_case_sensitive", "search_recursive_depth", 
                      "max_search_results"],
            "Viewer": ["lines_per_page", "hex_bytes_per_line", "max_file_size_view"],
            "History": ["max_history_size", "max_bookmarks"],
            "Performance": ["enable_progress_bars", "progress_bar_width", 
                           "copy_buffer_size"],
            "Security": ["allow_system_operations", "allow_root_operations", 
                        "safe_mode"],
            "UI": ["prompt_string", "show_banner", "auto_complete"],
            "Features": ["enable_hex_viewer", "enable_hash_generation", 
                        "enable_secure_delete", "enable_compression", 
                        "enable_metadata_view"],
        }
        
        for category, keys in categories.items():
            print(f"\n{Fore.GREEN}📁 {category}:{Style.RESET_ALL}")
            for key in keys:
                if key in data:
                    value = data[key]
                    if isinstance(value, bool):
                        value_str = f"{Fore.GREEN}ON{Style.RESET_ALL}" if value else f"{Fore.RED}OFF{Style.RESET_ALL}"
                    else:
                        value_str = f"{Fore.CYAN}{value}{Style.RESET_ALL}"
                    
                    print(f"  {key:30} = {value_str}")
        
        print(f"\n{Fore.YELLOW}Config file: {self.config_file}{Style.RESET_ALL}")
    
    def export_settings(self, export_path: str) -> bool:
        """Export settings to a file"""
        try:
            export_file = Path(export_path)
            with open(export_file, 'w') as f:
                json.dump(asdict(self.settings), f, indent=2)
            
            print(f"{Fore.GREEN}✅ Settings exported to {export_file}{Style.RESET_ALL}")
            return True
        except Exception as e:
            print(f"{Fore.RED}❌ Error exporting settings: {e}{Style.RESET_ALL}")
            return False
    
    def import_settings(self, import_path: str) -> bool:
        """Import settings from a file"""
        try:
            import_file = Path(import_path)
            if not import_file.exists():
                print(f"{Fore.RED}❌ Import file not found: {import_path}{Style.RESET_ALL}")
                return False
            
            with open(import_file, 'r') as f:
                data = json.load(f)
            
            # Update settings
            for key, value in data.items():
                if hasattr(self.settings, key):
                    setattr(self.settings, key, value)
            
            self.save()
            print(f"{Fore.GREEN}✅ Settings imported from {import_file}{Style.RESET_ALL}")
            return True
        except Exception as e:
            print(f"{Fore.RED}❌ Error importing settings: {e}{Style.RESET_ALL}")
            return False

# Global settings instance
_settings_manager: Optional[SettingsManager] = None

def get_settings_manager(config_dir: Optional[str] = None) -> SettingsManager:
    """Get or create global settings manager instance"""
    global _settings_manager
    if _settings_manager is None:
        _settings_manager = SettingsManager(config_dir)
    return _settings_manager

def get_setting(key: str, default: Any = None) -> Any:
    """Get a setting value from global settings"""
    return get_settings_manager().get(key, default)

def set_setting(key: str, value: Any) -> bool:
    """Set a setting value in global settings"""
    return get_settings_manager().set(key, value)

# Configuration constants
APP_NAME = "Kali File Manager"
APP_VERSION = "1.0.0"
APP_AUTHOR = "Kali Linux Community"
APP_DESCRIPTION = "Advanced file manager with security features for Kali Linux"

# Default paths
DEFAULT_PATHS = {
    "home": str(Path.home()),
    "desktop": str(Path.home() / "Desktop"),
    "downloads": str(Path.home() / "Downloads"),
    "documents": str(Path.home() / "Documents"),
    "pictures": str(Path.home() / "Pictures"),
    "music": str(Path.home() / "Music"),
    "videos": str(Path.home() / "Videos"),
    "config": str(Path.home() / ".config" / "kali-file-manager"),
    "data": str(Path.home() / ".local" / "share" / "kali-file-manager"),
}

# File type icons (for future GUI version)
FILE_TYPE_ICONS = {
    "directory": "📁",
    "file": "📄",
    "symlink": "🔗",
    "executable": "⚡",
    "image": "🖼️",
    "video": "🎬",
    "audio": "🎵",
    "archive": "📦",
    "document": "📝",
    "code": "💻",
    "config": "⚙️",
    "pdf": "📕",
    "presentation": "📊",
    "spreadsheet": "📈",
}

# Keyboard shortcuts
KEYBOARD_SHORTCUTS = {
    "quit": ["q", "exit", "quit"],
    "help": ["?", "help"],
    "clear": ["clear", "cls"],
    "up": ["..", "cd .."],
    "home": ["cd ~", "home"],
    "toggle_hidden": ["ls -a", "la"],
    "history": ["history", "h"],
    "bookmarks": ["bookmarks", "bm"],
    "settings": ["settings", "config"],
}