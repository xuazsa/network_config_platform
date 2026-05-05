# 预览面板# switch_config_generator/ui/preview_panel.py
"""预览面板"""
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QTextEdit, QPushButton, QApplication)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont

class PreviewPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        # 标题
        title = QLabel("配置命令预览")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-weight: bold; font-size: 14px;")
        layout.addWidget(title)
        
        # 终端风格预览区
        self.terminal = QTextEdit()
        self.terminal.setReadOnly(True)
        self.terminal.setFont(QFont("Courier New", 10))
        self.terminal.setStyleSheet("""
            QTextEdit {
                background-color: black;
                color: #00FF00;
                border: 1px solid #333;
                padding: 5px;
            }
        """)
        layout.addWidget(self.terminal)
        
        # 按钮
        btn_layout = QHBoxLayout()
        copy_btn = QPushButton("复制配置")
        copy_btn.clicked.connect(self.copy_config)
        export_btn = QPushButton("导出配置")
        export_btn.clicked.connect(self.export_config)
        clear_btn = QPushButton("清空预览")
        clear_btn.clicked.connect(self.clear_preview)
        
        btn_layout.addWidget(copy_btn)
        btn_layout.addWidget(export_btn)
        btn_layout.addWidget(clear_btn)
        layout.addLayout(btn_layout)
    
    def display(self, config_lines):
        self.terminal.clear()
        self.terminal.append("\n".join(config_lines))
    
    def copy_config(self):
        text = self.terminal.toPlainText()
        QApplication.clipboard().setText(text)
    
    def export_config(self):
        from PyQt5.QtWidgets import QFileDialog
        fileName, _ = QFileDialog.getSaveFileName(
            self, "导出配置", "", "Text Files (*.txt);;All Files (*)"
        )
        if fileName:
            if not fileName.endswith('.txt'):
                fileName += '.txt'
            with open(fileName, 'w', encoding='utf-8') as f:
                f.write(self.terminal.toPlainText())
    
    def clear_preview(self):
        self.terminal.clear()