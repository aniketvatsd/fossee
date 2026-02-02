"""
KPI Card Widget for Dashboard
"""
from PyQt5.QtWidgets import QFrame, QVBoxLayout, QHBoxLayout, QLabel
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont


class KPICard(QFrame):
    """Styled KPI card widget for displaying metrics."""
    
    COLORS = {
        'blue': ('#3b82f6', '#1d4ed8'),
        'green': ('#22c55e', '#15803d'),
        'purple': ('#a855f7', '#7e22ce'),
        'orange': ('#f97316', '#c2410c'),
        'cyan': ('#06b6d4', '#0891b2'),
        'pink': ('#ec4899', '#be185d'),
    }
    
    def __init__(self, title: str, value: str = "0", unit: str = "", 
                 icon: str = "📊", color: str = "blue", parent=None):
        super().__init__(parent)
        self.title = title
        self._value = value
        self.unit = unit
        self.icon = icon
        self.color = color
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the card UI."""
        primary, secondary = self.COLORS.get(self.color, self.COLORS['blue'])
        
        self.setStyleSheet(f"""
            KPICard {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(255, 255, 255, 0.1),
                    stop:1 rgba(255, 255, 255, 0.05));
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 16px;
                padding: 8px;
            }}
            KPICard:hover {{
                border: 1px solid {primary};
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(255, 255, 255, 0.12),
                    stop:1 rgba(255, 255, 255, 0.07));
            }}
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(12)
        
        # Header with icon
        header = QHBoxLayout()
        
        icon_label = QLabel(self.icon)
        icon_label.setStyleSheet(f"""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {primary}, stop:1 {secondary});
            padding: 10px;
            border-radius: 10px;
            font-size: 18px;
        """)
        icon_label.setFixedSize(44, 44)
        icon_label.setAlignment(Qt.AlignCenter)
        header.addWidget(icon_label)
        header.addStretch()
        
        layout.addLayout(header)
        
        # Value
        self.value_label = QLabel(self._value)
        self.value_label.setFont(QFont("Segoe UI", 28, QFont.Bold))
        self.value_label.setStyleSheet("color: white;")
        
        # Unit (inline with value)
        value_layout = QHBoxLayout()
        value_layout.setSpacing(5)
        value_layout.addWidget(self.value_label)
        
        if self.unit:
            unit_label = QLabel(self.unit)
            unit_label.setFont(QFont("Segoe UI", 14))
            unit_label.setStyleSheet("color: rgba(255, 255, 255, 0.5);")
            value_layout.addWidget(unit_label)
        
        value_layout.addStretch()
        layout.addLayout(value_layout)
        
        # Title
        title_label = QLabel(self.title)
        title_label.setFont(QFont("Segoe UI", 12))
        title_label.setStyleSheet("color: rgba(255, 255, 255, 0.6);")
        layout.addWidget(title_label)
        
        # Bottom accent line
        accent = QFrame()
        accent.setFixedHeight(3)
        accent.setStyleSheet(f"""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 {primary}, stop:1 {secondary});
            border-radius: 1px;
        """)
        layout.addWidget(accent)
    
    def set_value(self, value):
        """Update the displayed value."""
        self._value = str(value)
        self.value_label.setText(self._value)
