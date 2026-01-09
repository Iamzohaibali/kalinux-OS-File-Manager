#!/usr/bin/env python3
"""
Kali File Manager - Advanced file manager with security features
"""

import os
import sys
from colorama import init, Fore, Style
from src.core.file_manager import FileManager
from src.utils.display import DisplayManager

# Initialize colorama
init(autoreset=True)

def print_banner():
    """Display application banner"""
    banner = f"""
    {Fore.CYAN}╔══════════════════════════════════════════╗
    ║       {Fore.YELLOW}KALI FILE MANAGER v1.0{Fore.CYAN}           ║
    ║  Advanced File Manager with Security Features  ║
    ╚══════════════════════════════════════════╝{Style.RESET_ALL}
    """
    print(banner)

def main():
    """Main entry point"""
    print_banner()
    
    try:
        # Initialize managers
        display = DisplayManager()
        fm = FileManager(display)
        
        # Start main loop
        fm.run()
        
    except KeyboardInterrupt:
        print(f"\n{Fore.YELLOW}[!] Exiting... Goodbye!{Style.RESET_ALL}")
        sys.exit(0)
    except Exception as e:
        print(f"{Fore.RED}[ERROR] {str(e)}{Style.RESET_ALL}")
        sys.exit(1)

if __name__ == "__main__":
    main()