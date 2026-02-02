"""
Matplotlib Chart Widgets for PyQt5
"""
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QSizePolicy
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.backends.backend_qt5agg import NavigationToolbar2QT as NavigationToolbar
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
import numpy as np


# Configure matplotlib for dark theme
plt.style.use('dark_background')
plt.rcParams.update({
    'figure.facecolor': '#1e293b',
    'axes.facecolor': '#0f172a',
    'axes.edgecolor': '#334155',
    'axes.labelcolor': '#94a3b8',
    'text.color': '#e2e8f0',
    'xtick.color': '#94a3b8',
    'ytick.color': '#94a3b8',
    'grid.color': '#334155',
    'legend.facecolor': '#1e293b',
    'legend.edgecolor': '#334155',
})


class MplCanvas(FigureCanvas):
    """Matplotlib canvas for embedding charts in PyQt5."""
    
    def __init__(self, parent=None, width=5, height=4, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi, facecolor='#1e293b')
        self.axes = self.fig.add_subplot(111)
        super().__init__(self.fig)
        self.setParent(parent)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)


class DistributionBarChart(QWidget):
    """Bar chart for equipment type distribution."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.canvas = MplCanvas(self, width=6, height=4)
        layout.addWidget(self.canvas)
    
    def update_chart(self, data: dict):
        """Update chart with new data."""
        self.canvas.axes.clear()
        
        if not data:
            self.canvas.axes.text(0.5, 0.5, 'No data available',
                                   ha='center', va='center', color='#64748b')
            self.canvas.draw()
            return
        
        labels = list(data.keys())
        values = list(data.values())
        
        # Create gradient-like colors
        colors = plt.cm.viridis(np.linspace(0.3, 0.9, len(labels)))
        
        bars = self.canvas.axes.bar(labels, values, color=colors, edgecolor='white', linewidth=0.5)
        
        # Customize appearance
        self.canvas.axes.set_title('Equipment Type Distribution', fontsize=12, fontweight='bold', pad=15)
        self.canvas.axes.set_xlabel('Equipment Type', fontsize=10)
        self.canvas.axes.set_ylabel('Count', fontsize=10)
        self.canvas.axes.tick_params(axis='x', rotation=45, labelsize=8)
        self.canvas.axes.grid(axis='y', alpha=0.3)
        
        # Add value labels on bars
        for bar, value in zip(bars, values):
            height = bar.get_height()
            self.canvas.axes.annotate(f'{int(value)}',
                                       xy=(bar.get_x() + bar.get_width() / 2, height),
                                       xytext=(0, 3), textcoords="offset points",
                                       ha='center', va='bottom', fontsize=8, color='white')
        
        self.canvas.fig.tight_layout()
        self.canvas.draw()
    
    def save_chart(self, filepath: str):
        """Save chart as image."""
        self.canvas.fig.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='#1e293b')


class ParametersLineChart(QWidget):
    """Line chart for equipment parameters."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.canvas = MplCanvas(self, width=8, height=4)
        layout.addWidget(self.canvas)
    
    def update_chart(self, data: list):
        """Update chart with new data."""
        self.canvas.axes.clear()
        
        if not data:
            self.canvas.axes.text(0.5, 0.5, 'No data available',
                                   ha='center', va='center', color='#64748b')
            self.canvas.draw()
            return
        
        # Limit to first 20 items
        data = data[:20]
        
        indices = range(len(data))
        flowrates = [item.get('flowrate', 0) for item in data]
        pressures = [item.get('pressure', 0) for item in data]
        temperatures = [item.get('temperature', 0) for item in data]
        labels = [item.get('name', f'Eq-{i}')[:10] for i, item in enumerate(data)]
        
        # Plot lines
        self.canvas.axes.plot(indices, flowrates, 'o-', color='#6366f1', 
                               label='Flowrate (m³/h)', linewidth=2, markersize=4)
        self.canvas.axes.plot(indices, pressures, 's-', color='#22c55e', 
                               label='Pressure (bar)', linewidth=2, markersize=4)
        self.canvas.axes.plot(indices, temperatures, '^-', color='#f97316', 
                               label='Temperature (°C)', linewidth=2, markersize=4)
        
        # Customize appearance
        self.canvas.axes.set_title('Equipment Parameters', fontsize=12, fontweight='bold', pad=15)
        self.canvas.axes.set_xlabel('Equipment', fontsize=10)
        self.canvas.axes.set_ylabel('Value', fontsize=10)
        self.canvas.axes.set_xticks(indices)
        self.canvas.axes.set_xticklabels(labels, rotation=45, ha='right', fontsize=7)
        self.canvas.axes.legend(loc='upper right', fontsize=8)
        self.canvas.axes.grid(True, alpha=0.3)
        
        self.canvas.fig.tight_layout()
        self.canvas.draw()
    
    def save_chart(self, filepath: str):
        """Save chart as image."""
        self.canvas.fig.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='#1e293b')


class PieChart(QWidget):
    """Pie chart for equipment distribution."""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.canvas = MplCanvas(self, width=5, height=4)
        layout.addWidget(self.canvas)
    
    def update_chart(self, data: dict):
        """Update chart with new data."""
        self.canvas.axes.clear()
        
        if not data:
            self.canvas.axes.text(0.5, 0.5, 'No data available',
                                   ha='center', va='center', color='#64748b')
            self.canvas.draw()
            return
        
        labels = list(data.keys())
        values = list(data.values())
        
        # Create colors
        colors = plt.cm.viridis(np.linspace(0.3, 0.9, len(labels)))
        
        # Create pie chart
        wedges, texts, autotexts = self.canvas.axes.pie(
            values, labels=labels, autopct='%1.1f%%',
            colors=colors, startangle=90,
            wedgeprops={'edgecolor': '#0f172a', 'linewidth': 2}
        )
        
        # Style text
        for text in texts:
            text.set_fontsize(8)
            text.set_color('#e2e8f0')
        for autotext in autotexts:
            autotext.set_fontsize(7)
            autotext.set_color('white')
            autotext.set_fontweight('bold')
        
        self.canvas.axes.set_title('Equipment Type Breakdown', fontsize=12, fontweight='bold', pad=15)
        
        self.canvas.fig.tight_layout()
        self.canvas.draw()
    
    def save_chart(self, filepath: str):
        """Save chart as image."""
        self.canvas.fig.savefig(filepath, dpi=150, bbox_inches='tight', facecolor='#1e293b')
