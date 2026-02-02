"""
Dashboard Window for Desktop Application
Main window with KPI cards, charts, upload, and history
"""
from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
    QLabel, QPushButton, QListWidget, QListWidgetItem, QFileDialog,
    QMessageBox, QProgressBar, QFrame, QSplitter, QScrollArea,
    QSizePolicy, QGroupBox
)
from PyQt5.QtCore import Qt, QSize
from PyQt5.QtGui import QFont
from ui.widgets import KPICard, DistributionBarChart, ParametersLineChart, PieChart
from utils.workers import (
    FetchSummaryWorker, FetchHistoryWorker, 
    UploadWorker, DownloadReportWorker
)
from api.client import api_client
import os


class DashboardWindow(QMainWindow):
    """Main dashboard window with all features."""
    
    def __init__(self, user: dict):
        super().__init__()
        self.user = user
        self.current_dataset_id = None
        self.history_data = []
        self.workers = []  # Keep references to prevent garbage collection
        self.setup_ui()
        self.load_initial_data()
    
    def setup_ui(self):
        """Setup the dashboard UI."""
        self.setWindowTitle("Chemical Equipment Visualizer - Dashboard")
        self.setMinimumSize(1200, 800)
        self.showMaximized()
        
        # Central widget
        central = QWidget()
        self.setCentralWidget(central)
        
        main_layout = QVBoxLayout(central)
        main_layout.setContentsMargins(20, 20, 20, 20)
        main_layout.setSpacing(20)
        
        # Header
        header = self.create_header()
        main_layout.addWidget(header)
        
        # Content area with splitter
        splitter = QSplitter(Qt.Horizontal)
        
        # Left side - Main content
        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_layout.setSpacing(20)
        
        # KPI Cards
        kpi_container = self.create_kpi_section()
        left_layout.addWidget(kpi_container)
        
        # Charts
        charts_container = self.create_charts_section()
        left_layout.addWidget(charts_container, 1)
        
        splitter.addWidget(left_widget)
        
        # Right side - History panel
        history_panel = self.create_history_panel()
        splitter.addWidget(history_panel)
        
        # Set splitter sizes (75% left, 25% right)
        splitter.setSizes([900, 300])
        splitter.setHandleWidth(1)
        splitter.setStyleSheet("""
            QSplitter::handle {
                background: rgba(255, 255, 255, 0.1);
            }
        """)
        
        main_layout.addWidget(splitter, 1)
    
    def create_header(self):
        """Create the header section."""
        header = QFrame()
        header.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(255, 255, 255, 0.1),
                    stop:1 rgba(255, 255, 255, 0.05));
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 16px;
                padding: 10px;
            }
        """)
        
        layout = QHBoxLayout(header)
        layout.setContentsMargins(20, 15, 20, 15)
        
        # Logo and title
        title_layout = QHBoxLayout()
        
        logo = QLabel("⚗️")
        logo.setStyleSheet("""
            background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #6366f1, stop:1 #22c55e);
            padding: 12px;
            border-radius: 12px;
            font-size: 20px;
        """)
        logo.setFixedSize(50, 50)
        logo.setAlignment(Qt.AlignCenter)
        title_layout.addWidget(logo)
        
        title_text = QVBoxLayout()
        title = QLabel("Chemical Equipment Visualizer")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title.setStyleSheet("color: white; background: transparent; border: none;")
        title_text.addWidget(title)
        
        uname = self.user.get('username', 'User')
        display_name = 'Guest' if (uname or '').startswith('guest_') else uname
        welcome = QLabel(f"Welcome, {display_name}")
        welcome.setStyleSheet("color: rgba(165, 180, 252, 0.8); font-size: 12px; background: transparent; border: none;")
        title_text.addWidget(welcome)
        
        title_layout.addLayout(title_text)
        title_layout.addStretch()
        
        layout.addLayout(title_layout)
        layout.addStretch()
        
        # Action buttons
        self.refresh_btn = QPushButton("🔄 Refresh")
        self.refresh_btn.setObjectName("secondaryButton")
        self.refresh_btn.setCursor(Qt.PointingHandCursor)
        self.refresh_btn.clicked.connect(self.refresh_data)
        layout.addWidget(self.refresh_btn)
        
        self.upload_btn = QPushButton("📤 Upload CSV")
        self.upload_btn.setCursor(Qt.PointingHandCursor)
        self.upload_btn.clicked.connect(self.handle_upload)
        layout.addWidget(self.upload_btn)
        
        self.pdf_btn = QPushButton("📄 Download PDF")
        self.pdf_btn.setObjectName("secondaryButton")
        self.pdf_btn.setCursor(Qt.PointingHandCursor)
        self.pdf_btn.clicked.connect(self.handle_download_pdf)
        layout.addWidget(self.pdf_btn)
        
        self.export_btn = QPushButton("🖼️ Export Charts")
        self.export_btn.setObjectName("secondaryButton")
        self.export_btn.setCursor(Qt.PointingHandCursor)
        self.export_btn.clicked.connect(self.handle_export_charts)
        layout.addWidget(self.export_btn)
        
        logout_btn = QPushButton("🚪 Logout")
        logout_btn.setStyleSheet("""
            background: rgba(239, 68, 68, 0.2);
            border: 1px solid rgba(239, 68, 68, 0.3);
            color: #f87171;
        """)
        logout_btn.setCursor(Qt.PointingHandCursor)
        logout_btn.clicked.connect(self.handle_logout)
        layout.addWidget(logout_btn)
        
        return header
    
    def create_kpi_section(self):
        """Create the KPI cards section."""
        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        self.kpi_total = KPICard("Total Equipment", "0", "", "📦", "blue")
        self.kpi_flowrate = KPICard("Avg Flowrate", "0", "m³/h", "💧", "cyan")
        self.kpi_pressure = KPICard("Avg Pressure", "0", "bar", "📈", "green")
        self.kpi_temperature = KPICard("Avg Temperature", "0", "°C", "🌡️", "orange")
        
        layout.addWidget(self.kpi_total)
        layout.addWidget(self.kpi_flowrate)
        layout.addWidget(self.kpi_pressure)
        layout.addWidget(self.kpi_temperature)
        
        return container
    
    def create_charts_section(self):
        """Create the charts section."""
        container = QWidget()
        layout = QGridLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(15)
        
        # Bar chart
        bar_group = QGroupBox("Equipment Distribution")
        bar_layout = QVBoxLayout(bar_group)
        self.bar_chart = DistributionBarChart()
        bar_layout.addWidget(self.bar_chart)
        layout.addWidget(bar_group, 0, 0)
        
        # Pie chart
        pie_group = QGroupBox("Type Breakdown")
        pie_layout = QVBoxLayout(pie_group)
        self.pie_chart = PieChart()
        pie_layout.addWidget(self.pie_chart)
        layout.addWidget(pie_group, 0, 1)
        
        # Line chart (spans both columns)
        line_group = QGroupBox("Equipment Parameters")
        line_layout = QVBoxLayout(line_group)
        self.line_chart = ParametersLineChart()
        line_layout.addWidget(self.line_chart)
        layout.addWidget(line_group, 1, 0, 1, 2)
        
        return container
    
    def create_history_panel(self):
        """Create the history panel."""
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 rgba(255, 255, 255, 0.08),
                    stop:1 rgba(255, 255, 255, 0.04));
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 16px;
            }
        """)
        
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)
        
        # Header
        header = QLabel("📜 Recent Datasets")
        header.setFont(QFont("Segoe UI", 14, QFont.Bold))
        header.setStyleSheet("color: white; background: transparent; border: none;")
        layout.addWidget(header)
        
        # Progress bar (hidden by default)
        self.progress_bar = QProgressBar()
        self.progress_bar.setTextVisible(False)
        self.progress_bar.setFixedHeight(4)
        self.progress_bar.hide()
        layout.addWidget(self.progress_bar)
        
        # Status label
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: rgba(255, 255, 255, 0.5); font-size: 11px; background: transparent; border: none;")
        self.status_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.status_label)
        
        # History list
        self.history_list = QListWidget()
        self.history_list.setSpacing(5)
        self.history_list.itemClicked.connect(self.on_history_item_clicked)
        layout.addWidget(self.history_list, 1)
        
        return panel
    
    def load_initial_data(self):
        """Load initial data from API."""
        self.set_status("Loading data...")
        
        # Fetch history
        worker = FetchHistoryWorker()
        worker.success.connect(self.on_history_loaded)
        worker.error.connect(self.on_fetch_error)
        self.workers.append(worker)
        worker.start()
    
    def refresh_data(self):
        """Refresh all data."""
        self.load_initial_data()
    
    def on_history_loaded(self, result: dict):
        """Handle history data loaded."""
        self.history_data = result.get('datasets', [])
        self.update_history_list()
        
        if self.history_data:
            # Load latest dataset
            latest_id = self.history_data[0].get('id')
            self.load_dataset(latest_id)
        else:
            self.set_status("No datasets found. Upload a CSV to get started!")
            # Clear KPI and charts when no datasets
            self.kpi_total.set_value(0)
            self.kpi_flowrate.set_value("0")
            self.kpi_pressure.set_value("0")
            self.kpi_temperature.set_value("0")
            self.bar_chart.update_chart({})
            self.pie_chart.update_chart({})
            self.line_chart.update_chart([])
    
    def update_history_list(self):
        """Update the history list widget."""
        self.history_list.clear()
        
        for dataset in self.history_data:
            item = QListWidgetItem()
            item.setData(Qt.UserRole, dataset.get('id'))
            
            # Format display text
            filename = dataset.get('filename', 'Unknown')
            total = dataset.get('total_equipment', 0)
            uploaded = dataset.get('uploaded_at', '')[:16].replace('T', ' ')
            
            item.setText(f"📊 {filename}\n   {total} items • {uploaded}")
            item.setSizeHint(QSize(0, 60))
            
            self.history_list.addItem(item)
    
    def on_history_item_clicked(self, item: QListWidgetItem):
        """Handle history item click."""
        dataset_id = item.data(Qt.UserRole)
        if dataset_id != self.current_dataset_id:
            self.load_dataset(dataset_id)
    
    def load_dataset(self, dataset_id: str):
        """Load a specific dataset."""
        self.current_dataset_id = dataset_id
        self.set_status("Loading dataset...")
        
        worker = FetchSummaryWorker(dataset_id)
        worker.success.connect(self.on_summary_loaded)
        worker.error.connect(self.on_fetch_error)
        self.workers.append(worker)
        worker.start()
    
    def on_summary_loaded(self, data: dict):
        """Handle summary data loaded."""
        # Update KPI cards
        self.kpi_total.set_value(data.get('total_equipment', 0))
        self.kpi_flowrate.set_value(f"{data.get('avg_flowrate', 0):.1f}")
        self.kpi_pressure.set_value(f"{data.get('avg_pressure', 0):.1f}")
        self.kpi_temperature.set_value(f"{data.get('avg_temperature', 0):.1f}")
        
        # Update charts
        distribution = data.get('equipment_distribution', {})
        equipment_data = data.get('equipment_data', [])
        
        self.bar_chart.update_chart(distribution)
        self.pie_chart.update_chart(distribution)
        self.line_chart.update_chart(equipment_data)
        
        self.set_status(f"Loaded: {data.get('filename', 'Dataset')}")
    
    def on_fetch_error(self, error: str):
        """Handle fetch error."""
        self.set_status(f"Error: {error}")
    
    def handle_upload(self):
        """Handle upload button click."""
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Select CSV File", "", "CSV Files (*.csv)"
        )
        
        if not file_path:
            return
        
        self.set_loading(True)
        self.set_status("Uploading...")
        self.progress_bar.show()
        self.progress_bar.setValue(0)
        
        worker = UploadWorker(file_path)
        worker.success.connect(self.on_upload_success)
        worker.error.connect(self.on_upload_error)
        worker.progress.connect(self.progress_bar.setValue)
        self.workers.append(worker)
        worker.start()
    
    def on_upload_success(self, result: dict):
        """Handle successful upload."""
        self.set_loading(False)
        self.progress_bar.hide()
        
        dataset = result.get('dataset', {})
        self.set_status(f"Uploaded: {dataset.get('filename', 'Dataset')}")
        
        # Refresh data
        self.load_initial_data()
        
        QMessageBox.information(self, "Success", "Dataset uploaded successfully!")
    
    def on_upload_error(self, error: str):
        """Handle upload error."""
        self.set_loading(False)
        self.progress_bar.hide()
        self.set_status(f"Upload failed: {error}")
        
        QMessageBox.warning(self, "Upload Error", error)
    
    def handle_download_pdf(self):
        """Handle PDF download."""
        if not self.current_dataset_id:
            QMessageBox.warning(self, "Error", "No dataset selected")
            return
        
        # Ask for save location
        file_path, _ = QFileDialog.getSaveFileName(
            self, "Save PDF Report", f"equipment_report_{self.current_dataset_id}.pdf",
            "PDF Files (*.pdf)"
        )
        
        if not file_path:
            return
        
        self.set_loading(True)
        self.set_status("Generating PDF...")
        
        worker = DownloadReportWorker(self.current_dataset_id)
        worker.success.connect(lambda data: self.on_pdf_downloaded(data, file_path))
        worker.error.connect(self.on_pdf_error)
        self.workers.append(worker)
        worker.start()
    
    def on_pdf_downloaded(self, data: bytes, file_path: str):
        """Handle PDF downloaded."""
        self.set_loading(False)
        
        try:
            with open(file_path, 'wb') as f:
                f.write(data)
            
            self.set_status(f"PDF saved: {os.path.basename(file_path)}")
            QMessageBox.information(self, "Success", f"PDF report saved to:\n{file_path}")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to save PDF: {str(e)}")
    
    def on_pdf_error(self, error: str):
        """Handle PDF download error."""
        self.set_loading(False)
        self.set_status(f"PDF error: {error}")
        QMessageBox.warning(self, "Error", f"Failed to generate PDF: {error}")
    
    def handle_export_charts(self):
        """Export charts as PNG images."""
        if not self.current_dataset_id:
            QMessageBox.warning(self, "Error", "No dataset loaded")
            return
        
        # Ask for save directory
        directory = QFileDialog.getExistingDirectory(self, "Select Export Directory")
        
        if not directory:
            return
        
        try:
            # Export each chart
            self.bar_chart.save_chart(os.path.join(directory, "equipment_distribution.png"))
            self.pie_chart.save_chart(os.path.join(directory, "equipment_breakdown.png"))
            self.line_chart.save_chart(os.path.join(directory, "equipment_parameters.png"))
            
            self.set_status("Charts exported successfully!")
            QMessageBox.information(
                self, "Success", 
                f"Charts exported to:\n{directory}"
            )
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to export charts: {str(e)}")
    
    def handle_logout(self):
        """Handle logout."""
        reply = QMessageBox.question(
            self, "Confirm Logout",
            "Are you sure you want to logout?",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            api_client.logout()
            
            # Show login window
            from ui.login_window import LoginWindow
            self.login_window = LoginWindow()
            self.login_window.show()
            self.close()
    
    def set_loading(self, loading: bool):
        """Set loading state for buttons."""
        self.upload_btn.setEnabled(not loading)
        self.pdf_btn.setEnabled(not loading)
        self.export_btn.setEnabled(not loading)
        self.refresh_btn.setEnabled(not loading)
    
    def set_status(self, message: str):
        """Update status label."""
        self.status_label.setText(message)
