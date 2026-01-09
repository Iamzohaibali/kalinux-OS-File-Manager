import os
from colorama import Fore, Style

class HexViewer:
    """View file in hex format"""
    
    def __init__(self, display):
        self.display = display
    
    def view_hex(self, current_path, filename, bytes_per_line=16):
        """View file in hex and ASCII"""
        file_path = os.path.join(current_path, filename)
        
        if not os.path.exists(file_path):
            print(f"{Fore.RED}[ERROR] File not found: {filename}{Style.RESET_ALL}")
            return
        
        if os.path.isdir(file_path):
            print(f"{Fore.RED}[ERROR] '{filename}' is a directory{Style.RESET_ALL}")
            return
        
        try:
            file_size = os.path.getsize(file_path)
            
            print(f"\n{Fore.CYAN}🔢 Hex View: {filename} ({self.display.format_size(file_size)}){Style.RESET_ALL}")
            print(f"{Fore.YELLOW}━" * 80 + Style.RESET_ALL)
            
            offset = 0
            with open(file_path, 'rb') as f:
                while True:
                    chunk = f.read(bytes_per_line)
                    if not chunk:
                        break
                    
                    # Format offset
                    offset_hex = f"{offset:08X}"
                    
                    # Format hex bytes
                    hex_bytes = ' '.join(f"{b:02X}" for b in chunk)
                    
                    # Format ASCII representation
                    ascii_repr = ''
                    for b in chunk:
                        if 32 <= b <= 126:  # Printable ASCII
                            ascii_repr += chr(b)
                        else:
                            ascii_repr += '.'
                    
                    # Pad hex bytes for consistent width
                    hex_bytes = hex_bytes.ljust(bytes_per_line * 3 - 1)
                    
                    # Color code the output
                    print(f"{Fore.CYAN}{offset_hex}{Style.RESET_ALL}  ", end='')
                    
                    # Print hex bytes with color coding
                    hex_parts = hex_bytes.split(' ')
                    for i, hex_part in enumerate(hex_parts):
                        if i < len(chunk):
                            b = chunk[i]
                            if b == 0x00:
                                print(f"{Fore.BLACK}{hex_part}{Style.RESET_ALL} ", end='')
                            elif b < 0x20 or b == 0x7F:
                                # Control characters
                                print(f"{Fore.RED}{hex_part}{Style.RESET_ALL} ", end='')
                            elif b >= 0x20 and b <= 0x7E:
                                # Printable ASCII
                                print(f"{Fore.GREEN}{hex_part}{Style.RESET_ALL} ", end='')
                            else:
                                # Extended ASCII
                                print(f"{Fore.YELLOW}{hex_part}{Style.RESET_ALL} ", end='')
                        else:
                            print("   ", end='')
                    
                    print(f" {Fore.MAGENTA}|{ascii_repr}|{Style.RESET_ALL}")
                    
                    offset += len(chunk)
                    
                    # Pagination
                    if offset % (bytes_per_line * 20) == 0:
                        action = input(f"\n{Fore.CYAN}[Offset {offset:08X}] Press Enter for more, 'q' to quit: {Style.RESET_ALL}")
                        if action.lower() == 'q':
                            break
            
            print(f"\n{Fore.GREEN}✅ End of file (Total size: {offset} bytes, 0x{offset:X} hex){Style.RESET_ALL}")
            
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to view hex: {e}{Style.RESET_ALL}")