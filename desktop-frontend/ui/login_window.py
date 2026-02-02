"""
Login Window for Desktop Application
Guest login, username/password, and configurable API URL
"""
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QFrame, QSizePolicy
)
from PyQt5.QtCore import Qt, QSettings
from PyQt5.QtGui import QFont
from utils.workers import LoginWorker, GuestLoginWorker
from api.client import api_client, get_default_api_url


SETTINGS_ORG = "ChemicalEquipmentVisualizer"
SETTINGS_APP = "Desktop"
API_URL_KEY = "api_url"


class LoginWindow(QMainWindow):
    """Login window with animated styling."""
    
    def __init__(self):
        super().__init__()
        self.worker = None
        self.guest_worker = None
        self._load_api_url()
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the login window UI."""
        self.setWindowTitle("Chemical Equipment Visualizer - Login")
        self.setFixedSize(460, 680)
        self.setWindowFlags(self.windowFlags() | Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        
        # Main layout
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # Card container
        card = QFrame()
        card.setObjectName("loginCard")
        card.setStyleSheet("""
            #loginCard {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(30, 41, 59, 0.95),
                    stop:1 rgba(15, 23, 42, 0.98));
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 24px;
            }
        """)
        
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(40, 40, 40, 40)
        card_layout.setSpacing(20)
        
        # Logo/Icon section
        logo_container = QWidget()
        logo_layout = QHBoxLayout(logo_container)
        logo_layout.setAlignment(Qt.AlignCenter)
        
        logo_label = QLabel("⚗️")
        logo_label.setStyleSheet("""
            font-size: 48px;
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366f1, stop:1 #22c55e);
            padding: 20px;
            border-radius: 20px;
        """)
        logo_layout.addWidget(logo_label)
        card_layout.addWidget(logo_container)
        
        # Title
        title = QLabel("Chemical Equipment")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Segoe UI", 22, QFont.Bold))
        title.setStyleSheet("color: white; margin-top: 10px;")
        card_layout.addWidget(title)
        
        subtitle = QLabel("Parameter Visualizer")
        subtitle.setAlignment(Qt.AlignCenter)
        subtitle.setFont(QFont("Segoe UI", 14))
        subtitle.setStyleSheet("color: #a5b4fc; margin-bottom: 10px;")
        card_layout.addWidget(subtitle)
        
        hint = QLabel("Sign in or continue as guest")
        hint.setAlignment(Qt.AlignCenter)
        hint.setStyleSheet("color: rgba(255, 255, 255, 0.5); font-size: 12px; margin-bottom: 16px;")
        card_layout.addWidget(hint)
        
        # Continue as Guest button
        self.guest_btn = QPushButton("Continue as Guest")
        self.guest_btn.setMinimumHeight(48)
        self.guest_btn.setCursor(Qt.PointingHandCursor)
        self.guest_btn.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #14b8a6, stop:1 #0d9488);
                border: none;
                border-radius: 12px;
                color: white;
                font-weight: bold;
            }
            QPushButton:hover { background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0d9488, stop:1 #0f766e); }
            QPushButton:disabled { background: #475569; color: #94a3b8; }
        """)
        self.guest_btn.clicked.connect(self.handle_guest_login)
        card_layout.addWidget(self.guest_btn)
        
        # Divider
        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setStyleSheet("background: rgba(255, 255, 255, 0.15); max-height: 1px;")
        card_layout.addWidget(divider)
        
        divider_label = QLabel("or sign in with account")
        divider_label.setAlignment(Qt.AlignCenter)
        divider_label.setStyleSheet("color: rgba(255, 255, 255, 0.5); font-size: 11px;")
        card_layout.addWidget(divider_label)
        
        # Username field
        username_label = QLabel("Username")
        username_label.setStyleSheet("color: rgba(255, 255, 255, 0.7); font-size: 13px; font-weight: 500;")
        card_layout.addWidget(username_label)
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter your username")
        self.username_input.setMinimumHeight(48)
        card_layout.addWidget(self.username_input)
        
        # Password field
        password_label = QLabel("Password")
        password_label.setStyleSheet("color: rgba(255, 255, 255, 0.7); font-size: 13px; font-weight: 500;")
        card_layout.addWidget(password_label)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setMinimumHeight(48)
        self.password_input.returnPressed.connect(self.handle_login)
        card_layout.addWidget(self.password_input)
        
        # Spacer
        card_layout.addSpacing(10)
        
        # Login button
        self.login_btn = QPushButton("Sign In")
        self.login_btn.setMinimumHeight(52)
        self.login_btn.setCursor(Qt.PointingHandCursor)
        self.login_btn.clicked.connect(self.handle_login)
        card_layout.addWidget(self.login_btn)
        
        # Status label
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("color: #f87171; font-size: 12px;")
        card_layout.addWidget(self.status_label)
        
        # API URL (for deployed backend)
        api_url_label = QLabel("API URL (optional)")
        api_url_label.setStyleSheet("color: rgba(255, 255, 255, 0.5); font-size: 11px;")
        card_layout.addWidget(api_url_label)
        
        self.api_url_input = QLineEdit()
        self.api_url_input.setPlaceholderText("http://localhost:8000/api")
        self.api_url_input.setMinimumHeight(36)
        self.api_url_input.setText(self._get_stored_api_url())
        self.api_url_input.textChanged.connect(self._on_api_url_changed)
        card_layout.addWidget(self.api_url_input)
        
        # Info box
        info_box = QFrame()
        info_box.setStyleSheet("""
            background-color: rgba(99, 102, 241, 0.1);
            border: 1px solid rgba(99, 102, 241, 0.2);
            border-radius: 12px;
            padding: 10px;
        """)
        info_layout = QVBoxLayout(info_box)
        info_label = QLabel("💡 Guest = no signup. For account, run: python manage.py createsuperuser")
        info_label.setAlignment(Qt.AlignCenter)
        info_label.setWordWrap(True)
        info_label.setStyleSheet("color: rgba(165, 180, 252, 0.8); font-size: 11px;")
        info_layout.addWidget(info_label)
        card_layout.addWidget(info_box)
        
        # Add card to main layout
        layout.addWidget(card)
        
        # Center window on screen
        self.center_on_screen()
    
    def center_on_screen(self):
        """Center the window on the screen."""
        from PyQt5.QtWidgets import QDesktopWidget
        frame = self.frameGeometry()
        center = QDesktopWidget().availableGeometry().center()
        frame.moveCenter(center)
        self.move(frame.topLeft())
    
    def handle_login(self):
        """Handle login button click."""
        username = self.username_input.text().strip()
        password = self.password_input.text()
        
        if not username or not password:
            self.status_label.setText("Please enter username and password")
            return
        
        self.set_loading(True)
        self.status_label.setText("")
        
        # Start login worker
        self.worker = LoginWorker(username, password)
        self.worker.success.connect(self.on_login_success)
        self.worker.error.connect(self.on_login_error)
        self.worker.start()
    
    def _load_api_url(self):
        """Load API URL from settings and apply to client."""
        url = self._get_stored_api_url()
        api_client.set_base_url(url)
    
    def _get_stored_api_url(self) -> str:
        """Get API URL from settings or default."""
        settings = QSettings(SETTINGS_ORG, SETTINGS_APP)
        return settings.value(API_URL_KEY, get_default_api_url(), type=str)
    
    def _save_api_url(self, url: str):
        """Save API URL to settings."""
        if url and url.strip():
            settings = QSettings(SETTINGS_ORG, SETTINGS_APP)
            settings.setValue(API_URL_KEY, url.strip())
    
    def _on_api_url_changed(self, text: str):
        """Update api_client when URL changes."""
        url = text.strip() or get_default_api_url()
        api_client.set_base_url(url)
        self._save_api_url(url)
    
    def handle_guest_login(self):
        """Handle Continue as Guest."""
        self.set_loading(True)
        self.set_guest_loading(True)
        self.status_label.setText("")
        self.guest_worker = GuestLoginWorker()
        self.guest_worker.success.connect(self.on_login_success)
        self.guest_worker.error.connect(self.on_guest_error)
        self.guest_worker.start()
    
    def set_guest_loading(self, loading: bool):
        """Set guest button loading state."""
        self.guest_btn.setEnabled(not loading)
        self.guest_btn.setText("Continuing..." if loading else "Continue as Guest")
    
    def on_guest_error(self, error: str):
        """Handle guest login error."""
        self.set_loading(False)
        self.set_guest_loading(False)
        self.status_label.setText(error)
    
    def set_loading(self, loading: bool):
        """Set loading state for UI elements."""
        self.login_btn.setEnabled(not loading)
        self.username_input.setEnabled(not loading)
        self.password_input.setEnabled(not loading)
        self.guest_btn.setEnabled(not loading)
        self.login_btn.setText("Signing in..." if loading else "Sign In")
    
    def on_login_success(self, result: dict):
        """Handle successful login (username/password or guest)."""
        self.set_loading(False)
        self.set_guest_loading(False)
        
        # Open dashboard window
        from ui.dashboard_window import DashboardWindow
        self.dashboard = DashboardWindow(result.get("user", {}))
        self.dashboard.show()
        self.close()
    
    def on_login_error(self, error: str):
        """Handle login error."""
        self.set_loading(False)
        self.set_guest_loading(False)
        self.status_label.setText(error)
    
    # Allow window dragging
    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.drag_position = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()
    
    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton:
            self.move(event.globalPos() - self.drag_position)
            event.accept()
