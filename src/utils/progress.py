"""
Progress bar and status display utilities
"""

import sys
import time
import threading
from typing import Optional, Callable
from colorama import Fore, Style, init

# Initialize colorama
init(autoreset=True)

class ProgressBar:
    """Custom progress bar implementation"""
    
    def __init__(self, total: int, desc: str = "", width: int = 40):
        """
        Initialize progress bar
        
        Args:
            total: Total number of items/steps
            desc: Description to display
            width: Width of the progress bar in characters
        """
        self.total = total
        self.desc = desc
        self.width = width
        self.current = 0
        self.start_time = time.time()
        self.completed = False
        self._lock = threading.Lock()
        
    def update(self, n: int = 1) -> None:
        """Update progress by n items"""
        with self._lock:
            self.current += n
            if self.current > self.total:
                self.current = self.total
            self._display()
    
    def set_description(self, desc: str) -> None:
        """Update the description"""
        with self._lock:
            self.desc = desc
            self._display(clear=True)
    
    def _display(self, clear: bool = False) -> None:
        """Display the progress bar"""
        if clear:
            # Move cursor up one line and clear
            sys.stdout.write("\033[F\033[K")
        
        # Calculate percentage
        percent = self.current / self.total if self.total > 0 else 0
        
        # Calculate elapsed time
        elapsed = time.time() - self.start_time
        if self.current > 0 and elapsed > 0:
            items_per_second = self.current / elapsed
            remaining_items = self.total - self.current
            if items_per_second > 0:
                remaining_time = remaining_items / items_per_second
                time_str = f"{elapsed:.1f}s < {remaining_time:.1f}s"
            else:
                time_str = f"{elapsed:.1f}s"
        else:
            time_str = f"{elapsed:.1f}s"
        
        # Calculate progress bar
        bar_width = self.width - 2  # Account for brackets
        filled_width = int(bar_width * percent)
        empty_width = bar_width - filled_width
        
        # Create the bar
        bar = f"{Fore.GREEN}█" * filled_width + f"{Fore.WHITE}░" * empty_width
        
        # Format the line
        if self.desc:
            line = f"{Fore.CYAN}{self.desc:<20}{Style.RESET_ALL} [{bar}] {percent*100:6.2f}% ({self.current}/{self.total}) {time_str}"
        else:
            line = f"[{bar}] {percent*100:6.2f}% ({self.current}/{self.total}) {time_str}"
        
        # Print
        sys.stdout.write("\r" + line)
        sys.stdout.flush()
    
    def close(self) -> None:
        """Close the progress bar"""
        if not self.completed:
            self.completed = True
            self._display()
            sys.stdout.write("\n")
            sys.stdout.flush()
    
    def __enter__(self):
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

class Spinner:
    """Simple spinner for indeterminate progress"""
    
    def __init__(self, desc: str = ""):
        self.desc = desc
        self.spinning = False
        self._thread: Optional[threading.Thread] = None
        
    def _spin(self):
        """Spin animation"""
        chars = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
        idx = 0
        while self.spinning:
            sys.stdout.write(f"\r{Fore.CYAN}{chars[idx]}{Style.RESET_ALL} {self.desc}")
            sys.stdout.flush()
            idx = (idx + 1) % len(chars)
            time.sleep(0.1)
    
    def start(self):
        """Start the spinner"""
        if not self.spinning:
            self.spinning = True
            self._thread = threading.Thread(target=self._spin)
            self._thread.start()
    
    def stop(self):
        """Stop the spinner"""
        if self.spinning:
            self.spinning = False
            if self._thread:
                self._thread.join()
            sys.stdout.write("\r\033[K")  # Clear line
            sys.stdout.flush()
    
    def update_desc(self, desc: str):
        """Update the description"""
        self.desc = desc
    
    def __enter__(self):
        self.start()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.stop()

class MultiProgress:
    """Manage multiple progress bars"""
    
    def __init__(self):
        self.bars = []
        self.lock = threading.Lock()
        
    def create_bar(self, total: int, desc: str = "") -> ProgressBar:
        """Create and register a new progress bar"""
        with self.lock:
            bar = ProgressBar(total, desc)
            self.bars.append(bar)
            # Move cursor down for each existing bar
            for _ in self.bars[:-1]:
                sys.stdout.write("\n")
            bar._display()
            return bar
    
    def remove_bar(self, bar: ProgressBar) -> None:
        """Remove a progress bar"""
        with self.lock:
            if bar in self.bars:
                bar.close()
                self.bars.remove(bar)
                # Redisplay remaining bars
                self._redisplay_all()
    
    def _redisplay_all(self) -> None:
        """Redisplay all progress bars"""
        sys.stdout.write("\033[{}F".format(len(self.bars)))  # Move to start
        for bar in self.bars:
            bar._display(clear=True)
            sys.stdout.write("\n")
        sys.stdout.flush()

class DownloadProgress:
    """Specialized progress bar for downloads"""
    
    def __init__(self, total_bytes: int, desc: str = "Downloading"):
        self.total_bytes = total_bytes
        self.desc = desc
        self.received_bytes = 0
        self.start_time = time.time()
        self.last_update = time.time()
        self.last_received = 0
        
    def update(self, received: int) -> None:
        """Update download progress"""
        self.received_bytes = received
        current_time = time.time()
        
        # Calculate speed (only update every 0.5 seconds)
        if current_time - self.last_update > 0.5:
            speed = (received - self.last_received) / (current_time - self.last_update)
            self.last_update = current_time
            self.last_received = received
            
            # Calculate percentage
            percent = (received / self.total_bytes) * 100 if self.total_bytes > 0 else 0
            
            # Format speed
            if speed < 1024:
                speed_str = f"{speed:.1f} B/s"
            elif speed < 1024 * 1024:
                speed_str = f"{speed/1024:.1f} KB/s"
            else:
                speed_str = f"{speed/(1024*1024):.1f} MB/s"
            
            # Format sizes
            from .display import DisplayManager
            display = DisplayManager()
            received_str = display.format_size(received)
            total_str = display.format_size(self.total_bytes)
            
            # Calculate ETA
            elapsed = current_time - self.start_time
            if speed > 0 and received < self.total_bytes:
                remaining = (self.total_bytes - received) / speed
                eta_str = f"ETA: {self._format_time(remaining)}"
            else:
                eta_str = ""
            
            # Create progress bar
            bar_width = 30
            filled = int((percent / 100) * bar_width)
            bar = f"{Fore.GREEN}█" * filled + f"{Fore.WHITE}░" * (bar_width - filled)
            
            # Display
            line = f"\r{Fore.CYAN}{self.desc}:{Style.RESET_ALL} [{bar}] {percent:5.1f}% {received_str}/{total_str} {speed_str} {eta_str}"
            sys.stdout.write(line)
            sys.stdout.flush()
    
    def _format_time(self, seconds: float) -> str:
        """Format time in seconds to HH:MM:SS or MM:SS"""
        if seconds < 60:
            return f"{int(seconds)}s"
        elif seconds < 3600:
            minutes = int(seconds // 60)
            secs = int(seconds % 60)
            return f"{minutes}:{secs:02d}"
        else:
            hours = int(seconds // 3600)
            minutes = int((seconds % 3600) // 60)
            secs = int(seconds % 60)
            return f"{hours}:{minutes:02d}:{secs:02d}"
    
    def finish(self) -> None:
        """Finish and display final stats"""
        elapsed = time.time() - self.start_time
        avg_speed = self.total_bytes / elapsed if elapsed > 0 else 0
        
        # Format average speed
        if avg_speed < 1024:
            speed_str = f"{avg_speed:.1f} B/s"
        elif avg_speed < 1024 * 1024:
            speed_str = f"{avg_speed/1024:.1f} KB/s"
        else:
            speed_str = f"{avg_speed/(1024*1024):.1f} MB/s"
        
        print(f"\n{Fore.GREEN}✅ Download complete! {speed_str} in {elapsed:.1f}s{Style.RESET_ALL}")

class ProgressManager:
    """Central manager for all progress indicators"""
    
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, 'initialized'):
            self.multi_progress = MultiProgress()
            self.active_spinners = []
            self.initialized = True
    
    def create_progress_bar(self, total: int, desc: str = "") -> ProgressBar:
        """Create a progress bar"""
        return self.multi_progress.create_bar(total, desc)
    
    def create_spinner(self, desc: str = "") -> Spinner:
        """Create a spinner"""
        spinner = Spinner(desc)
        self.active_spinners.append(spinner)
        return spinner
    
    def show_progress_iter(self, iterable, desc: str = "", total: Optional[int] = None):
        """
        Wrap an iterable with a progress bar
        
        Usage:
            for item in progress_manager.show_progress_iter(items, "Processing"):
                # process item
        """
        if total is None:
            try:
                total = len(iterable)
            except TypeError:
                total = None
        
        with self.create_progress_bar(total or 0, desc) as bar:
            for item in iterable:
                yield item
                bar.update(1)
    
    def show_download_progress(self, total_bytes: int, desc: str = "Downloading"):
        """Create a download progress tracker"""
        return DownloadProgress(total_bytes, desc)
    
    def cleanup(self):
        """Clean up all progress indicators"""
        # Remove all spinners
        for spinner in self.active_spinners[:]:
            spinner.stop()
            self.active_spinners.remove(spinner)
        
        # Clear any remaining output
        sys.stdout.write("\033[K")  # Clear line
        sys.stdout.flush()

# Global instance for easy access
progress_manager = ProgressManager()

# Convenience functions
def progress_bar(total: int, desc: str = ""):
    """Convenience function to create a progress bar"""
    return progress_manager.create_progress_bar(total, desc)

def spinner(desc: str = ""):
    """Convenience function to create a spinner"""
    return progress_manager.create_spinner(desc)

def progress_iter(iterable, desc: str = "", total: Optional[int] = None):
    """Convenience function for progress-wrapped iteration"""
    return progress_manager.show_progress_iter(iterable, desc, total)