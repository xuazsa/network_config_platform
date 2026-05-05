# switch_config_generator/widgets/editable_table.py
"""可编辑表格组件"""
from PyQt5.QtWidgets import QTableWidget, QAbstractItemView, QMenu, QAction
from PyQt5.QtCore import Qt, pyqtSignal

# 主窗口（整合所有UI）
import sys
import re
import json
from datetime import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QTabWidget, QVBoxLayout, QHBoxLayout,
                             QGroupBox, QLabel, QComboBox, QLineEdit, QTextEdit, QPushButton,
                             QScrollArea, QListWidget, QListWidgetItem, QDialog, QFileDialog,
                             QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
                             QMenu, QAction, QCheckBox, QMessageBox, QGridLayout)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QIntValidator

class EditableTableWidget(QTableWidget):
    editRequested = pyqtSignal(int)  # 行号信号
    deleteRequested = pyqtSignal(int)  # 删除信号

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            row = self.rowAt(event.pos().y())
            if row >= 0:
                self.editRequested.emit(row)
        super().mouseDoubleClickEvent(event)

    def show_context_menu(self, pos):
        row = self.rowAt(pos.y())
        if row >= 0:
            menu = QMenu()
            edit_action = QAction("编辑", self)
            edit_action.triggered.connect(lambda: self.editRequested.emit(row))
            delete_action = QAction("删除", self)
            delete_action.triggered.connect(lambda: self.deleteRequested.emit(row))
            menu.addAction(edit_action)
            menu.addAction(delete_action)
            menu.exec_(self.viewport().mapToGlobal(pos))
class EditableTableWidget(QTableWidget):
    editRequested = pyqtSignal(int)    # 行号信号
    deleteRequested = pyqtSignal(int)  # 删除信号

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.LeftButton:
            row = self.rowAt(event.pos().y())
            if row >= 0:
                self.editRequested.emit(row)
        super().mouseDoubleClickEvent(event)

    def show_context_menu(self, pos):
        row = self.rowAt(pos.y())
        if row >= 0:
            menu = QMenu()
            edit_action = QAction("编辑", self)
            edit_action.triggered.connect(lambda: self.editRequested.emit(row))
            delete_action = QAction("删除", self)
            delete_action.triggered.connect(lambda: self.deleteRequested.emit(row))
            menu.addAction(edit_action)
            menu.addAction(delete_action)
            menu.exec_(self.viewport().mapToGlobal(pos))