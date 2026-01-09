"""
Input validation and sanitization utilities
"""

import os
import re
import stat
from pathlib import Path
from typing import Union, Tuple, Optional, List
from colorama import Fore, Style

class Validators:
    """Input validation utilities"""
    
    # Common dangerous file patterns
    DANGEROUS_PATTERNS = [
        r'\.\./',  # Directory traversal
        r'\.\.\\',  # Directory traversal (Windows)
        r'/',  # Absolute path
        r'\\',  # Absolute path (Windows)
        r'~',  # Home directory
    ]
    
    # Restricted filenames (system files)
    RESTRICTED_NAMES = [
        '.', '..',
        'CON', 'PRN', 'AUX', 'NUL',
        'COM1', 'COM2', 'COM3', 'COM4', 'COM5', 'COM6', 'COM7', 'COM8', 'COM9',
        'LPT1', 'LPT2', 'LPT3', 'LPT4', 'LPT5', 'LPT6', 'LPT7', 'LPT8', 'LPT9',
    ]
    
    # File extensions to treat with caution
    DANGEROUS_EXTENSIONS = [
        '.exe', '.bat', '.cmd', '.sh', '.bash', '.ps1',
        '.py', '.php', '.js', '.html', '.htm',
        '.jar', '.class', '.so', '.dll',
    ]
    
    @staticmethod
    def validate_filename(filename: str) -> Tuple[bool, str]:
        """
        Validate a filename for safety
        
        Returns: (is_valid, error_message)
        """
        if not filename or filename.strip() == "":
            return False, "Filename cannot be empty"
        
        # Check for null bytes
        if '\x00' in filename:
            return False, "Filename cannot contain null bytes"
        
        # Check for restricted names
        if filename.upper() in Validators.RESTRICTED_NAMES:
            return False, f"'{filename}' is a restricted system name"
        
        # Check for dangerous patterns
        for pattern in Validators.DANGEROUS_PATTERNS:
            if re.search(pattern, filename):
                return False, f"Filename contains dangerous pattern: {pattern}"
        
        # Check length
        if len(filename) > 255:
            return False, "Filename too long (max 255 characters)"
        
        # Check for invalid characters
        invalid_chars = '<>:"/\\|?*'
        for char in invalid_chars:
            if char in filename:
                return False, f"Filename contains invalid character: '{char}'"
        
        # Check for control characters
        for char in filename:
            if ord(char) < 32:
                return False, "Filename contains control characters"
        
        return True, ""
    
    @staticmethod
    def validate_path(path: str, check_exists: bool = False, 
                     check_writable: bool = False, 
                     check_readable: bool = False) -> Tuple[bool, str]:
        """
        Validate a file path
        
        Args:
            path: Path to validate
            check_exists: Check if path exists
            check_writable: Check if path is writable
            check_readable: Check if path is readable
            
        Returns: (is_valid, error_message)
        """
        try:
            # Convert to absolute path
            abs_path = os.path.abspath(path)
            
            # Check for null bytes
            if '\x00' in path:
                return False, "Path cannot contain null bytes"
            
            # Check if path exists
            if check_exists and not os.path.exists(abs_path):
                return False, f"Path does not exist: {abs_path}"
            
            if os.path.exists(abs_path):
                # Check if readable
                if check_readable and not os.access(abs_path, os.R_OK):
                    return False, f"Path is not readable: {abs_path}"
                
                # Check if writable
                if check_writable and not os.access(abs_path, os.W_OK):
                    return False, f"Path is not writable: {abs_path}"
            
            return True, ""
            
        except Exception as e:
            return False, f"Path validation error: {str(e)}"
    
    @staticmethod
    def validate_permission_string(perms: str) -> Tuple[bool, str]:
        """
        Validate a permission string (e.g., "755", "rwxr-xr-x")
        
        Returns: (is_valid, error_message)
        """
        if not perms:
            return False, "Permission string cannot be empty"
        
        # Check octal format (e.g., 755)
        if perms.isdigit():
            if len(perms) != 3 and len(perms) != 4:
                return False, "Octal permissions must be 3 or 4 digits"
            
            for digit in perms:
                if int(digit) > 7:
                    return False, f"Invalid octal digit: {digit} (must be 0-7)"
            
            return True, ""
        
        # Check symbolic format (e.g., u+x, g-w)
        if re.match(r'^[ugoa]*[+-=][rwxXst]*$', perms):
            return True, ""
        
        # Check full symbolic format (e.g., rwxr-xr-x)
        if len(perms) == 9 and all(c in 'rwx-' for c in perms):
            return True, ""
        elif len(perms) == 10 and all(c in 'rwx-' for c in perms[:9]) and perms[9] in 'st':
            return True, ""
        
        return False, f"Invalid permission format: {perms}"
    
    @staticmethod
    def validate_file_size(size_str: str) -> Tuple[bool, Optional[int], str]:
        """
        Validate and parse a file size string (e.g., "10MB", "1.5GB")
        
        Returns: (is_valid, size_in_bytes, error_message)
        """
        if not size_str:
            return False, None, "Size string cannot be empty"
        
        pattern = r'^(\d+(?:\.\d+)?)\s*([KMGT]B?|B?)$'
        match = re.match(pattern, size_str.upper().replace(' ', ''))
        
        if not match:
            return False, None, f"Invalid size format: {size_str}. Use format like '10MB', '1.5GB'"
        
        number = float(match.group(1))
        unit = match.group(2)
        
        # Convert to bytes
        multipliers = {
            'B': 1,
            'KB': 1024,
            'K': 1024,
            'MB': 1024 ** 2,
            'M': 1024 ** 2,
            'GB': 1024 ** 3,
            'G': 1024 ** 3,
            'TB': 1024 ** 4,
            'T': 1024 ** 4,
        }
        
        if unit not in multipliers:
            return False, None, f"Unknown unit: {unit}"
        
        size_bytes = int(number * multipliers[unit])
        
        # Check reasonable limits
        if size_bytes <= 0:
            return False, None, "Size must be positive"
        if size_bytes > 10 * 1024 ** 4:  # 10TB
            return False, None, "Size too large (max 10TB)"
        
        return True, size_bytes, ""
    
    @staticmethod
    def validate_search_pattern(pattern: str) -> Tuple[bool, str]:
        """
        Validate a search pattern for safety
        
        Returns: (is_valid, error_message)
        """
        if not pattern:
            return False, "Search pattern cannot be empty"
        
        # Check for path traversal attempts
        if pattern == '..' or pattern.startswith('../') or pattern.startswith('..\\'):
            return False, "Search pattern contains path traversal attempt"
        
        # Check for absolute paths
        if pattern.startswith('/') or (len(pattern) > 1 and pattern[1] == ':'):
            return False, "Search pattern cannot be an absolute path"
        
        # Check length
        if len(pattern) > 100:
            return False, "Search pattern too long (max 100 characters)"
        
        # Allow wildcards * and ? for pattern matching
        return True, ""
    
    @staticmethod
    def validate_hex_string(hex_str: str) -> Tuple[bool, str]:
        """
        Validate a hexadecimal string
        
        Returns: (is_valid, error_message)
        """
        if not hex_str:
            return False, "Hex string cannot be empty"
        
        # Remove spaces and colons
        clean_hex = re.sub(r'[:\s]', '', hex_str)
        
        # Check if valid hex
        if not re.match(r'^[0-9A-Fa-f]+$', clean_hex):
            return False, "Invalid hexadecimal string"
        
        # Check length
        if len(clean_hex) % 2 != 0:
            return False, "Hex string must have even number of characters"
        
        return True, ""
    
    @staticmethod
    def validate_hash_type(hash_type: str) -> Tuple[bool, str]:
        """
        Validate hash algorithm type
        
        Returns: (is_valid, error_message)
        """
        valid_hashes = ['md5', 'sha1', 'sha256', 'sha512', 'sha3_256', 'sha3_512']
        
        if hash_type.lower() not in valid_hashes:
            return False, f"Invalid hash type. Valid types: {', '.join(valid_hashes)}"
        
        return True, ""
    
    @staticmethod
    def validate_compression_level(level: Union[str, int]) -> Tuple[bool, Optional[int], str]:
        """
        Validate compression level (0-9)
        
        Returns: (is_valid, level, error_message)
        """
        try:
            if isinstance(level, str):
                if not level.isdigit():
                    return False, None, "Compression level must be a number"
                level = int(level)
            
            if level < 0 or level > 9:
                return False, None, "Compression level must be between 0 and 9"
            
            return True, level, ""
        except ValueError:
            return False, None, "Invalid compression level"
    
    @staticmethod
    def is_safe_to_delete(path: str, force: bool = False) -> Tuple[bool, str, dict]:
        """
        Check if it's safe to delete a path
        
        Returns: (is_safe, warning_message, analysis)
        """
        analysis = {
            'path': path,
            'exists': False,
            'type': None,
            'size': 0,
            'file_count': 0,
            'dir_count': 0,
            'is_system': False,
            'is_hidden': False,
            'is_executable': False,
            'is_large': False,
            'warnings': []
        }
        
        try:
            if not os.path.exists(path):
                return True, "Path does not exist", analysis
            
            analysis['exists'] = True
            
            # Check if it's a hidden file/directory
            analysis['is_hidden'] = os.path.basename(path).startswith('.')
            
            # Check if it's a system directory
            system_dirs = ['/', '/bin', '/sbin', '/usr', '/etc', '/boot', '/lib', '/lib64']
            if path in system_dirs or any(path.startswith(dir + '/') for dir in system_dirs):
                analysis['is_system'] = True
                analysis['warnings'].append("This appears to be a system directory")
            
            if os.path.isfile(path):
                analysis['type'] = 'file'
                analysis['size'] = os.path.getsize(path)
                
                # Check if executable
                analysis['is_executable'] = os.access(path, os.X_OK)
                
                # Check if large
                analysis['is_large'] = analysis['size'] > 100 * 1024 * 1024  # 100MB
                
                # Check file extension
                ext = os.path.splitext(path)[1].lower()
                if ext in Validators.DANGEROUS_EXTENSIONS:
                    analysis['warnings'].append(f"File has potentially dangerous extension: {ext}")
                
            elif os.path.isdir(path):
                analysis['type'] = 'directory'
                
                # Calculate directory size and contents
                from .helpers import Helpers
                total_size, file_count, dir_count = Helpers.calculate_directory_size(path)
                analysis['size'] = total_size
                analysis['file_count'] = file_count
                analysis['dir_count'] = dir_count
                analysis['is_large'] = total_size > 100 * 1024 * 1024  # 100MB
                
                if file_count > 1000 or dir_count > 100:
                    analysis['warnings'].append(f"Directory contains {file_count} files and {dir_count} subdirectories")
            
            # Build warning message
            warnings = analysis['warnings']
            if warnings:
                if force:
                    message = f"⚠️  Warnings (deleting anyway): " + "; ".join(warnings)
                    return True, message, analysis
                else:
                    message = f"⚠️  Warnings: " + "; ".join(warnings)
                    return False, message, analysis
            
            return True, "", analysis
            
        except Exception as e:
            return False, f"Error analyzing path: {str(e)}", analysis
    
    @staticmethod
    def sanitize_input(input_str: str, max_length: int = 1000) -> str:
        """
        Sanitize user input to prevent injection attacks
        
        Args:
            input_str: Input string to sanitize
            max_length: Maximum allowed length
            
        Returns: Sanitized string
        """
        if not input_str:
            return ""
        
        # Truncate to max length
        if len(input_str) > max_length:
            input_str = input_str[:max_length]
        
        # Remove null bytes
        input_str = input_str.replace('\x00', '')
        
        # Remove control characters (except newline and tab)
        input_str = ''.join(char for char in input_str if ord(char) >= 32 or char in '\n\t')
        
        # Remove potential command injection characters
        dangerous = [';', '|', '&', '`', '$', '(', ')', '{', '}', '[', ']', '<', '>']
        for char in dangerous:
            input_str = input_str.replace(char, '')
        
        return input_str.strip()
    
    @staticmethod
    def validate_url(url: str) -> Tuple[bool, str]:
        """
        Validate a URL for basic safety
        
        Returns: (is_valid, error_message)
        """
        if not url:
            return False, "URL cannot be empty"
        
        # Basic URL pattern
        pattern = r'^(https?|ftp)://[^\s/$.?#].[^\s]*$'
        
        if not re.match(pattern, url, re.IGNORECASE):
            return False, "Invalid URL format"
        
        # Check for local file access attempts
        local_patterns = ['file://', 'localhost', '127.0.0.1', '192.168.', '10.', '172.']
        for pattern in local_patterns:
            if pattern in url.lower():
                return False, f"URL appears to be local: contains '{pattern}'"
        
        return True, ""
    
    @staticmethod
    def is_valid_integer(value: str, min_val: Optional[int] = None, 
                        max_val: Optional[int] = None) -> Tuple[bool, Optional[int], str]:
        """
        Validate if string is a valid integer within range
        
        Returns: (is_valid, integer_value, error_message)
        """
        try:
            int_value = int(value)
            
            if min_val is not None and int_value < min_val:
                return False, None, f"Value must be at least {min_val}"
            
            if max_val is not None and int_value > max_val:
                return False, None, f"Value must be at most {max_val}"
            
            return True, int_value, ""
        except ValueError:
            return False, None, "Value must be a valid integer"

class PathSanitizer:
    """Path sanitization utilities"""
    
    @staticmethod
    def sanitize_path(user_path: str, base_dir: Optional[str] = None) -> Tuple[bool, str, str]:
        """
        Sanitize a user-provided path to prevent directory traversal
        
        Args:
            user_path: User-provided path
            base_dir: Base directory to restrict paths to (if None, uses current dir)
            
        Returns: (is_safe, sanitized_path, error_message)
        """
        if base_dir is None:
            base_dir = os.getcwd()
        
        # Sanitize input
        user_path = Validators.sanitize_input(user_path, 1000)
        
        # Expand user home directory
        if user_path.startswith('~'):
            user_path = os.path.expanduser(user_path)
        
        # Make path absolute
        if not os.path.isabs(user_path):
            user_path = os.path.join(base_dir, user_path)
        
        # Normalize path (resolve .. and .)
        normalized = os.path.normpath(user_path)
        
        # Check if path is within base directory
        try:
            # Get real path (resolve symlinks)
            real_path = os.path.realpath(normalized)
            real_base = os.path.realpath(base_dir)
            
            # Ensure path is within base directory
            if not real_path.startswith(real_base):
                return False, "", f"Path traversal attempt detected: {user_path}"
            
            return True, real_path, ""
            
        except Exception as e:
            return False, "", f"Error sanitizing path: {str(e)}"
    
    @staticmethod
    def get_safe_temp_filename(prefix: str = "kfm_", suffix: str = ".tmp") -> str:
        """
        Generate a safe temporary filename
        """
        import tempfile
        import uuid
        
        # Create a unique filename
        unique_id = str(uuid.uuid4())[:8]
        filename = f"{prefix}{unique_id}{suffix}"
        
        # Validate it
        is_valid, error = Validators.validate_filename(filename)
        if not is_valid:
            # Fallback to tempfile's safe name
            with tempfile.NamedTemporaryFile(prefix=prefix, suffix=suffix, delete=False) as f:
                filename = os.path.basename(f.name)
        
        return filename