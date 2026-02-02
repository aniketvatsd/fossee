"""
Threaded Workers for API Operations
Prevents UI blocking during network operations
"""
from PyQt5.QtCore import QThread, pyqtSignal
from api.client import api_client, APIError
from typing import Optional


class LoginWorker(QThread):
    """Worker thread for login operation."""
    
    success = pyqtSignal(dict)
    error = pyqtSignal(str)
    
    def __init__(self, username: str, password: str):
        super().__init__()
        self.username = username
        self.password = password
    
    def run(self):
        try:
            result = api_client.login(self.username, self.password)
            self.success.emit(result)
        except APIError as e:
            self.error.emit(str(e))
        except Exception as e:
            self.error.emit(f"Connection error: {str(e)}")


class GuestLoginWorker(QThread):
    """Worker thread for guest login."""
    
    success = pyqtSignal(dict)
    error = pyqtSignal(str)
    
    def run(self):
        try:
            result = api_client.guest_login()
            self.success.emit(result)
        except APIError as e:
            self.error.emit(str(e))
        except Exception as e:
            self.error.emit(f"Connection error: {str(e)}")


class UploadWorker(QThread):
    """Worker thread for CSV upload operation."""
    
    success = pyqtSignal(dict)
    error = pyqtSignal(str)
    progress = pyqtSignal(int)
    
    def __init__(self, file_path: str):
        super().__init__()
        self.file_path = file_path
    
    def run(self):
        try:
            self.progress.emit(50)  # Show progress
            result = api_client.upload_csv(self.file_path)
            self.progress.emit(100)
            self.success.emit(result)
        except APIError as e:
            self.error.emit(str(e))
        except Exception as e:
            self.error.emit(f"Upload error: {str(e)}")


class FetchSummaryWorker(QThread):
    """Worker thread for fetching dataset summary."""
    
    success = pyqtSignal(dict)
    error = pyqtSignal(str)
    
    def __init__(self, dataset_id: Optional[str] = None):
        super().__init__()
        self.dataset_id = dataset_id
    
    def run(self):
        try:
            result = api_client.get_summary(self.dataset_id)
            self.success.emit(result)
        except APIError as e:
            self.error.emit(str(e))
        except Exception as e:
            self.error.emit(f"Fetch error: {str(e)}")


class FetchHistoryWorker(QThread):
    """Worker thread for fetching dataset history."""
    
    success = pyqtSignal(dict)
    error = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
    
    def run(self):
        try:
            result = api_client.get_history()
            self.success.emit(result)
        except APIError as e:
            self.error.emit(str(e))
        except Exception as e:
            self.error.emit(f"Fetch error: {str(e)}")


class DownloadReportWorker(QThread):
    """Worker thread for downloading PDF report."""
    
    success = pyqtSignal(bytes)
    error = pyqtSignal(str)
    
    def __init__(self, dataset_id: Optional[str] = None):
        super().__init__()
        self.dataset_id = dataset_id
    
    def run(self):
        try:
            result = api_client.download_report(self.dataset_id)
            self.success.emit(result)
        except APIError as e:
            self.error.emit(str(e))
        except Exception as e:
            self.error.emit(f"Download error: {str(e)}")
