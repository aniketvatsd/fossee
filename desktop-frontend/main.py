"""
Chemical Equipment Visualizer - Desktop Application
PyQt5-based desktop client for the Django REST API
"""
import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPalette, QColor
from ui.login_window import LoginWindow


def setup_dark_theme(app):
    """Configure dark theme for the application."""
    app.setStyle('Fusion')
    
    # Dark palette
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(15, 23, 42))
    palette.setColor(QPalette.WindowText, Qt.white)
    palette.setColor(QPalette.Base, QColor(30, 41, 59))
    palette.setColor(QPalette.AlternateBase, QColor(51, 65, 85))
    palette.setColor(QPalette.ToolTipBase, QColor(30, 41, 59))
    palette.setColor(QPalette.ToolTipText, Qt.white)
    palette.setColor(QPalette.Text, Qt.white)
    palette.setColor(QPalette.Button, QColor(51, 65, 85))
    palette.setColor(QPalette.ButtonText, Qt.white)
    palette.setColor(QPalette.BrightText, Qt.red)
    palette.setColor(QPalette.Link, QColor(99, 102, 241))
    palette.setColor(QPalette.Highlight, QColor(99, 102, 241))
    palette.setColor(QPalette.HighlightedText, Qt.white)
    
    # Disabled colors
    palette.setColor(QPalette.Disabled, QPalette.WindowText, QColor(127, 127, 127))
    palette.setColor(QPalette.Disabled, QPalette.Text, QColor(127, 127, 127))
    palette.setColor(QPalette.Disabled, QPalette.ButtonText, QColor(127, 127, 127))
    
    app.setPalette(palette)
    
    # Global stylesheet
    app.setStyleSheet("""
        QMainWindow, QDialog {
            background-color: #0f172a;
        }
        
        QLabel {
            color: white;
        }
        
        QLineEdit {
            padding: 12px 16px;
            background-color: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            color: white;
            font-size: 14px;
        }
        
        QLineEdit:focus {
            border: 1px solid #6366f1;
            background-color: rgba(99, 102, 241, 0.1);
        }
        
        QPushButton {
            padding: 12px 24px;
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366f1, stop:1 #8b5cf6);
            border: none;
            border-radius: 12px;
            color: white;
            font-size: 14px;
            font-weight: bold;
        }
        
        QPushButton:hover {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #818cf8, stop:1 #a78bfa);
        }
        
        QPushButton:pressed {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #4f46e5, stop:1 #7c3aed);
        }
        
        QPushButton:disabled {
            background: #475569;
            color: #94a3b8;
        }
        
        QPushButton#secondaryButton {
            background: rgba(255, 255, 255, 0.1);
            border: 1px solid rgba(255, 255, 255, 0.2);
        }
        
        QPushButton#secondaryButton:hover {
            background: rgba(255, 255, 255, 0.2);
        }
        
        QListWidget {
            background-color: rgba(255, 255, 255, 0.05);
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            padding: 8px;
        }
        
        QListWidget::item {
            padding: 12px;
            border-radius: 8px;
            margin: 2px 0;
        }
        
        QListWidget::item:selected {
            background-color: rgba(99, 102, 241, 0.3);
        }
        
        QListWidget::item:hover {
            background-color: rgba(255, 255, 255, 0.1);
        }
        
        QScrollBar:vertical {
            background: #1e293b;
            width: 8px;
            border-radius: 4px;
        }
        
        QScrollBar::handle:vertical {
            background: qlineargradient(y1:0, y2:1, stop:0 #6366f1, stop:1 #8b5cf6);
            border-radius: 4px;
            min-height: 20px;
        }
        
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
            height: 0;
        }
        
        QGroupBox {
            font-weight: bold;
            border: 1px solid rgba(255, 255, 255, 0.1);
            border-radius: 12px;
            margin-top: 12px;
            padding-top: 12px;
            background-color: rgba(255, 255, 255, 0.02);
        }
        
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 16px;
            padding: 0 8px;
            color: #a5b4fc;
        }
        
        QProgressBar {
            background-color: rgba(255, 255, 255, 0.1);
            border: none;
            border-radius: 6px;
            height: 8px;
            text-align: center;
        }
        
        QProgressBar::chunk {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366f1, stop:1 #22c55e);
            border-radius: 6px;
        }
        
        QMessageBox {
            background-color: #1e293b;
        }
        
        QMessageBox QLabel {
            color: white;
        }
    """)


def main():
    """Main entry point for the desktop application."""
    # Enable high DPI scaling
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    
    app = QApplication(sys.argv)
    app.setApplicationName("Chemical Equipment Visualizer")
    app.setOrganizationName("FOSSEE")
    
    # Set default font
    font = QFont("Segoe UI", 10)
    app.setFont(font)
    
    # Apply dark theme
    setup_dark_theme(app)
    
    # Show login window
    login_window = LoginWindow()
    login_window.show()
    
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
