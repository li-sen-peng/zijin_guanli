import logging
import os
import sys
from datetime import datetime
from io import StringIO

class GuiLogHandler(logging.Handler):
    def __init__(self):
        super().__init__()
        self.callback = None
    
    def set_callback(self, callback):
        self.callback = callback
    
    def emit(self, record):
        try:
            msg = self.format(record)
            if self.callback:
                self.callback(record.levelname, msg)
        except Exception:
            self.handleError(record)

class FundLogger:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._init_logger()
        return cls._instance
    
    def _init_logger(self):
        log_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logs')
        os.makedirs(log_dir, exist_ok=True)
        
        log_file = os.path.join(log_dir, f'fund_{datetime.now().strftime("%Y%m%d")}.log')
        
        self.logger = logging.getLogger('fund_manager')
        self.logger.setLevel(logging.DEBUG)
        self.logger.propagate = True
        
        formatter = logging.Formatter(
            '%(asctime)s - %(levelname)s - %(module)s:%(funcName)s:%(lineno)d - %(message)s'
        )
        
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)
        file_handler.setFormatter(formatter)
        
        console_handler = logging.StreamHandler()
        console_handler.setLevel(logging.INFO)
        console_handler.setFormatter(formatter)
        
        self.gui_handler = GuiLogHandler()
        self.gui_handler.setLevel(logging.DEBUG)
        self.gui_handler.setFormatter(formatter)
        
        self.logger.addHandler(file_handler)
        self.logger.addHandler(console_handler)
        self.logger.addHandler(self.gui_handler)
    
    def set_gui_callback(self, callback):
        self.gui_handler.set_callback(callback)
    
    def debug(self, message):
        self.logger.debug(message)
    
    def info(self, message):
        self.logger.info(message)
    
    def warning(self, message):
        self.logger.warning(message)
    
    def error(self, message):
        self.logger.error(message)
    
    def critical(self, message):
        self.logger.critical(message)

logger = FundLogger()

class StdoutRedirect:
    def __init__(self, callback):
        self.callback = callback
        self.original_stdout = sys.stdout
        self.original_stderr = sys.stderr
    
    def write(self, text):
        self.original_stdout.write(text)
        if text.strip():
            self.callback('STDOUT', text.strip())
    
    def flush(self):
        self.original_stdout.flush()

class StderrRedirect:
    def __init__(self, callback):
        self.callback = callback
        self.original_stderr = sys.stderr
    
    def write(self, text):
        self.original_stderr.write(text)
        if text.strip():
            self.callback('ERROR', text.strip())
    
    def flush(self):
        self.original_stderr.flush()