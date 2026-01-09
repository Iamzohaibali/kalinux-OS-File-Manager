import os
import mimetypes
from colorama import Fore, Style

class FileViewer:
    """View text file contents"""
    
    def __init__(self, display):
        self.display = display
    
    def view_text_file(self, current_path, filename, lines_per_page=20):
        """View text file with pagination"""
        file_path = os.path.join(current_path, filename)
        
        if not os.path.exists(file_path):
            print(f"{Fore.RED}[ERROR] File not found: {filename}{Style.RESET_ALL}")
            return
        
        if os.path.isdir(file_path):
            print(f"{Fore.RED}[ERROR] '{filename}' is a directory{Style.RESET_ALL}")
            return
        
        # Check if file is text
        mime_type, _ = mimetypes.guess_type(file_path)
        if mime_type and not mime_type.startswith('text/'):
            print(f"{Fore.YELLOW}[WARNING] File may not be text (MIME: {mime_type}){Style.RESET_ALL}")
            confirm = input(f"{Fore.YELLOW}Continue anyway? (y/N): {Style.RESET_ALL}")
            if confirm.lower() != 'y':
                return
        
        try:
            file_size = os.path.getsize(file_path)
            if file_size > 10 * 1024 * 1024:  # 10MB
                print(f"{Fore.YELLOW}[WARNING] File is large ({self.display.format_size(file_size)}){Style.RESET_ALL}")
                confirm = input(f"{Fore.YELLOW}Continue? (y/N): {Style.RESET_ALL}")
                if confirm.lower() != 'y':
                    return
            
            print(f"\n{Fore.CYAN}📖 Viewing: {filename} ({self.display.format_size(file_size)}){Style.RESET_ALL}")
            print(f"{Fore.YELLOW}━" * 80 + Style.RESET_ALL)
            
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                line_num = 0
                while True:
                    lines = []
                    for _ in range(lines_per_page):
                        line = f.readline()
                        if not line:
                            break
                        lines.append(line)
                    
                    if not lines:
                        if line_num == 0:
                            print(f"{Fore.YELLOW}[INFO] File is empty{Style.RESET_ALL}")
                        break
                    
                    # Display lines with line numbers
                    for i, line in enumerate(lines):
                        line_num += 1
                        # Remove trailing newline for display
                        line_display = line.rstrip('\n')
                        # Truncate very long lines
                        if len(line_display) > 150:
                            line_display = line_display[:147] + "..."
                        
                        # Color code based on content
                        if line_display.strip().startswith('#') or line_display.strip().startswith('//'):
                            # Comments
                            print(f"{Fore.CYAN}{line_num:6} │ {line_display}{Style.RESET_ALL}")
                        elif line_display.strip().startswith('def ') or line_display.strip().startswith('class '):
                            # Function/class definitions
                            print(f"{Fore.GREEN}{line_num:6} │ {line_display}{Style.RESET_ALL}")
                        elif any(keyword in line_display for keyword in ['import ', 'from ', 'require ', 'include ']):
                            # Imports/includes
                            print(f"{Fore.MAGENTA}{line_num:6} │ {line_display}{Style.RESET_ALL}")
                        elif line_display.strip().startswith('<?') or line_display.strip().startswith('<'):
                            # XML/HTML tags
                            print(f"{Fore.BLUE}{line_num:6} │ {line_display}{Style.RESET_ALL}")
                        else:
                            print(f"{Fore.WHITE}{line_num:6} │ {line_display}{Style.RESET_ALL}")
                    
                    # Check if we've reached EOF
                    if len(lines) < lines_per_page:
                        break
                    
                    # Prompt for next page
                    print(f"\n{Fore.YELLOW}━" * 80 + Style.RESET_ALL)
                    action = input(f"{Fore.CYAN}[Line {line_num}] Press Enter for more, 'q' to quit, or enter line number: {Style.RESET_ALL}")
                    
                    if action.lower() == 'q':
                        break
                    elif action.isdigit():
                        try:
                            target_line = int(action)
                            if target_line > line_num:
                                # Skip forward
                                skip_lines = target_line - line_num - 1
                                for _ in range(skip_lines):
                                    f.readline()
                                    line_num += 1
                            elif target_line < line_num:
                                print(f"{Fore.YELLOW}[INFO] Can't go backwards in file stream{Style.RESET_ALL}")
                        except:
                            pass
            
            print(f"\n{Fore.GREEN}✅ End of file{Style.RESET_ALL}")
            
        except UnicodeDecodeError:
            print(f"{Fore.RED}[ERROR] Could not decode file as UTF-8 text{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}Try using 'hex' command to view binary files{Style.RESET_ALL}")
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to view file: {e}{Style.RESET_ALL}")