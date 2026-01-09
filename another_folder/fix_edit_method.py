import re

# Read the file
with open('src/core/file_manager.py', 'r') as f:
    content = f.read()

# Find the edit_file method and fix its indentation
# Look for the pattern from "def edit_file" to the next method
pattern = r'(def edit_file\(self, args\):\s*\n\s*""".*?"""\s*\n)(.*?)(?=\n\s*def|\Z)'
match = re.search(pattern, content, re.DOTALL)

if match:
    # Fix the indentation of the method body
    method_header = match.group(1)
    method_body = match.group(2)
    
    # Fix indentation (each line should have 8 spaces)
    lines = method_body.split('\n')
    fixed_lines = []
    for line in lines:
        if line.strip() == '':
            fixed_lines.append('')
        elif line.startswith(' ' * 4):
            # Already has 4 spaces, add 4 more
            fixed_lines.append(' ' * 8 + line[4:])
        elif line.startswith(' ' * 8):
            # Already has 8 spaces, keep as is
            fixed_lines.append(line)
        else:
            # Add 8 spaces
            fixed_lines.append(' ' * 8 + line)
    
    fixed_body = '\n'.join(fixed_lines)
    fixed_method = method_header + fixed_body
    
    # Replace in content
    content = content.replace(match.group(0), fixed_method)
    
    # Write back
    with open('src/core/file_manager.py', 'w') as f:
        f.write(content)
    
    print("✅ Fixed edit_file method indentation!")
else:
    print("⚠️ Could not find edit_file method. Fixing manually...")
    
    # Manual fix - replace the bad method with good one
    bad_method = '''    def edit_file(self, args):
        """Edit a text file"""
        if not args:
         print(f"{Fore.YELLOW}Usage: edit <filename>{Style.RESET_ALL}")
         return
    
    file_name = args[0] # type: ignore
    file_path = os.path.join(self.current_path, file_name) # type: ignore
    
    if not os.path.exists(file_path):
        print(f"{Fore.YELLOW}File doesn't exist. Creating new file...{Style.RESET_ALL}")
    
    try:
        # Read existing content if file exists
        content = ""
        if os.path.exists(file_path):
            with open(file_path, 'r') as f:
                content = f.read()
        
        print(f"\n{Fore.CYAN}📝 Editing: {file_name}{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}━" * 60 + Style.RESET_ALL)
        print(f"{Fore.GREEN}Current content (press Ctrl+D to save):{Style.RESET_ALL}")
        print(content)
        print(f"{Fore.YELLOW}━" * 60 + Style.RESET_ALL)
        print(f"{Fore.CYAN}Enter new content below (press Ctrl+D when done):{Style.RESET_ALL}")
        
        # Get new content from user
        new_lines = []
        try:
            while True:
                line = input()
                new_lines.append(line)
        except EOFError:  # Ctrl+D pressed
            pass
        
        new_content = "\n".join(new_lines)
        
        # Write to file
        with open(file_path, 'w') as f:
            f.write(new_content)
        
        print(f"{Fore.GREEN}✅ File saved: {file_name}{Style.RESET_ALL}")
        
    except Exception as e:
        print(f"{Fore.RED}[ERROR] Failed to edit file: {e}{Style.RESET_ALL}")
    
    input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")'''
    
    good_method = '''    def edit_file(self, args):
        """Edit a text file"""
        if not args:
            print(f"{Fore.YELLOW}Usage: edit <filename>{Style.RESET_ALL}")
            return
        
        file_name = args[0]
        file_path = os.path.join(self.current_path, file_name)
        
        if not os.path.exists(file_path):
            print(f"{Fore.YELLOW}File doesn't exist. Creating new file...{Style.RESET_ALL}")
        
        try:
            # Read existing content if file exists
            content = ""
            if os.path.exists(file_path):
                with open(file_path, 'r') as f:
                    content = f.read()
            
            print(f"\n{Fore.CYAN}📝 Editing: {file_name}{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}━" * 60 + Style.RESET_ALL)
            print(f"{Fore.GREEN}Current content (press Ctrl+D to save):{Style.RESET_ALL}")
            print(content)
            print(f"{Fore.YELLOW}━" * 60 + Style.RESET_ALL)
            print(f"{Fore.CYAN}Enter new content below (press Ctrl+D when done):{Style.RESET_ALL}")
            
            # Get new content from user
            new_lines = []
            try:
                while True:
                    line = input()
                    new_lines.append(line)
            except EOFError:  # Ctrl+D pressed
                pass
            
            new_content = "\n".join(new_lines)
            
            # Write to file
            with open(file_path, 'w') as f:
                f.write(new_content)
            
            print(f"{Fore.GREEN}✅ File saved: {file_name}{Style.RESET_ALL}")
            
        except Exception as e:
            print(f"{Fore.RED}[ERROR] Failed to edit file: {e}{Style.RESET_ALL}")
        
        input(f"{Fore.YELLOW}Press Enter to continue...{Style.RESET_ALL}")'''
    
    content = content.replace(bad_method, good_method)
    with open('src/core/file_manager.py', 'w') as f:
        f.write(content)
    print("✅ Manually fixed edit_file method!")
