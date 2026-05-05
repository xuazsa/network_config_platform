"""主窗口 - 标签页整合"""
import sys
import os

from PyQt5.QtWidgets import (QMainWindow, QTabWidget, QWidget, QVBoxLayout,
                             QLabel, QMessageBox, QApplication)
from PyQt5.QtCore import Qt


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("网络配置管理平台 v2.0")
        self.setGeometry(100, 100, 1300, 850)
        self.init_ui()
    
    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QVBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.tabs = QTabWidget()
        
        # 标签页1：设备管理
        self.device_tab = self.create_device_tab()
        self.tabs.addTab(self.device_tab, "📋 设备管理")
        
        # 标签页2：配置生成
        self.config_tab = self.create_config_tab()
        self.tabs.addTab(self.config_tab, "⚙️ 配置生成")
        
        layout.addWidget(self.tabs)
    
    def create_device_tab(self):
        """创建设备管理标签页"""
        try:
            from ui.device_panel import DevicePanel
            from database.db_manager_device import DatabaseManager
            
            db = DatabaseManager()
            panel = DevicePanel(db)
            return panel
        except Exception as e:
            import traceback
            w = QWidget()
            layout = QVBoxLayout(w)
            layout.addWidget(QLabel(f"设备管理加载失败:\n{traceback.format_exc()}"))
            return w
    
    def create_config_tab(self):
        """创建配置生成标签页"""
        try:
            from ui.config_panel import ConfigPanel
            return ConfigPanel()
        except Exception as e:
            w = QWidget()
            QVBoxLayout(w).addWidget(QLabel(f"配置生成加载失败:\n{str(e)}"))
            return w