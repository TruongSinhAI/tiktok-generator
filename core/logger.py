import logging
import os
import sys
from datetime import datetime
from typing import Optional
import colorama
from colorama import Fore, Back, Style

# Initialize colorama for Windows
colorama.init()


class ColoredFormatter(logging.Formatter):
    """Custom formatter with colors for different log levels"""
    
    COLORS = {
        'DEBUG': Fore.CYAN,
        'INFO': Fore.GREEN,
        'WARNING': Fore.YELLOW,
        'ERROR': Fore.RED,
        'CRITICAL': Fore.RED + Back.WHITE,
    }
    
    def format(self, record):
        # Add timestamp and level colors
        timestamp = datetime.now().strftime("%H:%M:%S")
        level_color = self.COLORS.get(record.levelname, Fore.WHITE)
        
        # Format the message
        message = super().format(record)
        
        # Add color and formatting
        formatted = f"{Fore.BLUE}[{timestamp}]{Style.RESET_ALL} {level_color}[{record.levelname}]{Style.RESET_ALL} {message}"
        
        return formatted


class TikTokLogger:
    """Centralized logging system for TikTok Generator"""
    
    def __init__(self, name: str = "TikTokGenerator", log_to_file: bool = True):
        self.logger = logging.getLogger(name)
        self.logger.setLevel(logging.DEBUG)
        
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # Create console handler
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setLevel(logging.DEBUG)
        console_handler.setFormatter(ColoredFormatter())
        self.logger.addHandler(console_handler)
        
        # Create file handler if requested
        if log_to_file:
            self._setup_file_logging()
    
    def _setup_file_logging(self):
        """Setup file logging with rotation"""
        log_dir = os.path.join(os.path.dirname(__file__), '..', 'logs')
        os.makedirs(log_dir, exist_ok=True)
        
        # Create log file with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        log_file = os.path.join(log_dir, f"tiktok_generator_{timestamp}.log")
        
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        
        # File formatter (no colors)
        file_formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
        )
        file_handler.setFormatter(file_formatter)
        
        self.logger.addHandler(file_handler)
        self.debug(f"📁 Log file created: {log_file}")
    
    def debug(self, message: str, **kwargs):
        """Log debug message"""
        self.logger.debug(f"🔍 {message}", **kwargs)
    
    def info(self, message: str, **kwargs):
        """Log info message"""
        self.logger.info(f"ℹ️  {message}", **kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message"""
        self.logger.warning(f"⚠️  {message}", **kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error message"""
        self.logger.error(f"❌ {message}", **kwargs)
    
    def critical(self, message: str, **kwargs):
        """Log critical message"""
        self.logger.critical(f"🚨 {message}", **kwargs)
    
    def step(self, step_name: str, details: str = ""):
        """Log a processing step"""
        if details:
            self.info(f"🔄 {step_name}: {details}")
        else:
            self.info(f"🔄 {step_name}")
    
    def success(self, message: str, **kwargs):
        """Log success message"""
        self.info(f"✅ {message}", **kwargs)
    
    def progress(self, current: int, total: int, message: str = ""):
        """Log progress"""
        percentage = (current / total) * 100 if total > 0 else 0
        progress_msg = f"📊 Progress: {current}/{total} ({percentage:.1f}%)"
        if message:
            progress_msg += f" - {message}"
        self.info(progress_msg)
    
    def separator(self, title: str = ""):
        """Log a separator line"""
        line = "=" * 60
        if title:
            padding = (60 - len(title) - 2) // 2
            line = "=" * padding + f" {title} " + "=" * padding
        self.info(line)


# Global logger instance
logger = TikTokLogger()


def get_logger(name: Optional[str] = None) -> TikTokLogger:
    """Get logger instance"""
    if name:
        return TikTokLogger(name)
    return logger