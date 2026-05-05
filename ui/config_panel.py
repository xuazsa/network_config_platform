"""交换机配置生成面板"""
import json
from datetime import datetime

from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGroupBox,
                             QLabel, QComboBox, QLineEdit, QTextEdit, QPushButton,
                             QScrollArea, QTableWidget, QTableWidgetItem, QHeaderView,
                             QAbstractItemView, QMenu, QAction, QCheckBox, QMessageBox,
                             QFileDialog, QDialog, QGridLayout, QApplication)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont


class EditableTableWidget(QTableWidget):
    editRequested = pyqtSignal(int)
    deleteRequested = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self.show_context_menu)
        self.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.setEditTriggers(QAbstractItemView.NoEditTriggers)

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
            menu.addAction("编辑", lambda: self.editRequested.emit(row))
            menu.addAction("删除", lambda: self.deleteRequested.emit(row))
            menu.exec_(self.viewport().mapToGlobal(pos))


class ConfigPanel(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.vlan_configs = []
        self.port_configs = []
        self.static_routes = []
        self.dhcp_pools = []
        self.ip_bindings = []
        self.combo_configs = []
        self.console_config = None
        self.init_ui()
    
    def init_ui(self):
        main = QHBoxLayout(self)
        main.setContentsMargins(5, 5, 5, 5)
        
        # 左侧配置区
        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 5, 0)
        self.init_left_panel(left_layout)
        
        # 右侧预览区
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(5, 0, 0, 0)
        self.init_right_panel(right_layout)
        
        main.addWidget(left, 65)
        main.addWidget(right, 35)
    
    def init_left_panel(self, layout):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        content = QWidget()
        cl = QVBoxLayout(content)
        
        # 厂商选择
        g1 = QGroupBox("设备厂商")
        h1 = QHBoxLayout()
        self.vendor_combo = QComboBox()
        self.vendor_combo.addItems(["华为交换机", "华三交换机", "思科交换机", "锐捷交换机", 
                             "华为无线路由器", "华三无线路由器", "其他无线路由器"])
        h1.addWidget(QLabel("厂商:"))
        h1.addWidget(self.vendor_combo)
        g1.setLayout(h1)
        cl.addWidget(g1)
        
        # 设备命名
        g2 = QGroupBox("设备命名")
        h2 = QHBoxLayout()
        self.device_name = QLineEdit()
        self.device_name.setPlaceholderText("设备名称")
        self.disable_info = QCheckBox("关闭信息中心")
        h2.addWidget(QLabel("名称:"))
        h2.addWidget(self.device_name)
        h2.addWidget(self.disable_info)
        g2.setLayout(h2)
        cl.addWidget(g2)
        
        # VLAN配置
        g3 = QGroupBox("VLAN配置")
        v3 = QVBoxLayout()
        h3a = QHBoxLayout()
        self.batch_vlan = QLineEdit()
        self.batch_vlan.setPlaceholderText("如: 10 20 30 或 10 to 20")
        h3a.addWidget(QLabel("批量:"))
        h3a.addWidget(self.batch_vlan)
        v3.addLayout(h3a)
        
        btn_vlan = QPushButton("添加VLAN")
        btn_vlan.clicked.connect(self.add_vlan)
        v3.addWidget(btn_vlan)
        
        self.vlan_table = EditableTableWidget()
        self.vlan_table.setColumnCount(3)
        self.vlan_table.setHorizontalHeaderLabels(["VLAN ID", "名称", "IP/掩码"])
        self.vlan_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.vlan_table.editRequested.connect(lambda r: self.del_vlan(r))
        self.vlan_table.deleteRequested.connect(lambda r: self.del_vlan(r))
        v3.addWidget(self.vlan_table)
        g3.setLayout(v3)
        cl.addWidget(g3)
        
        # 端口配置
                # WiFi配置（无线路由器专用）
        self.wifi_group = QGroupBox("WiFi配置（无线路由器）")
        wifi_layout = QVBoxLayout()
        
        hw1 = QHBoxLayout()
        self.wifi_ssid = QLineEdit()
        self.wifi_ssid.setPlaceholderText("WiFi名称")
        hw1.addWidget(QLabel("WiFi名称(SSID):"))
        hw1.addWidget(self.wifi_ssid)
        wifi_layout.addLayout(hw1)
        
        hw2 = QHBoxLayout()
        self.wifi_password = QLineEdit()
        self.wifi_password.setPlaceholderText("WiFi密码（至少8位）")
        self.wifi_password.setEchoMode(QLineEdit.Password)
        hw2.addWidget(QLabel("WiFi密码:"))
        hw2.addWidget(self.wifi_password)
        wifi_layout.addLayout(hw2)
        
        hw3 = QHBoxLayout()
        self.wifi_channel = QComboBox()
        self.wifi_channel.addItems(["自动", "1", "6", "11", "36", "40", "44", "48", "149", "153", "157", "161"])
        self.wifi_band = QComboBox()
        self.wifi_band.addItems(["2.4GHz", "5GHz", "双频"])
        hw3.addWidget(QLabel("信道:"))
        hw3.addWidget(self.wifi_channel)
        hw3.addWidget(QLabel("频段:"))
        hw3.addWidget(self.wifi_band)
        wifi_layout.addLayout(hw3)
        
        hw4 = QHBoxLayout()
        self.wifi_encryption = QComboBox()
        self.wifi_encryption.addItems(["WPA2-PSK", "WPA3-SAE", "WPA2/WPA3混合", "WPA-PSK", "不加密"])
        self.wifi_hide = QCheckBox("隐藏SSID")
        hw4.addWidget(QLabel("加密方式:"))
        hw4.addWidget(self.wifi_encryption)
        hw4.addWidget(self.wifi_hide)
        wifi_layout.addLayout(hw4)
        
        # 管理密码
        hw5 = QHBoxLayout()
        self.admin_password = QLineEdit()
        self.admin_password.setPlaceholderText("路由器管理密码")
        self.admin_password.setEchoMode(QLineEdit.Password)
        self.admin_ip = QLineEdit()
        self.admin_ip.setPlaceholderText("管理IP（默认192.168.1.1）")
        hw5.addWidget(QLabel("管理密码:"))
        hw5.addWidget(self.admin_password)
        hw5.addWidget(QLabel("管理IP:"))
        hw5.addWidget(self.admin_ip)
        wifi_layout.addLayout(hw5)
        
        hw6 = QHBoxLayout()
        self.dhcp_enable = QCheckBox("启用DHCP")
        self.dhcp_enable.setChecked(True)
        self.dhcp_start = QLineEdit()
        self.dhcp_start.setPlaceholderText("DHCP起始IP")
        self.dhcp_end = QLineEdit()
        self.dhcp_end.setPlaceholderText("DHCP结束IP")
        hw6.addWidget(self.dhcp_enable)
        hw6.addWidget(QLabel("起始:"))
        hw6.addWidget(self.dhcp_start)
        hw6.addWidget(QLabel("结束:"))
        hw6.addWidget(self.dhcp_end)
        wifi_layout.addLayout(hw6)
        
        self.wifi_group.setLayout(wifi_layout)
        cl.addWidget(self.wifi_group)
        
        # 根据厂商选择显示/隐藏WiFi配置
        self.vendor_combo.currentTextChanged.connect(self.on_vendor_changed)
        self.wifi_group.setVisible(False)

        g4 = QGroupBox("端口配置")
        v4 = QVBoxLayout()
        h4a = QHBoxLayout()
        self.port_mode = QComboBox()
        self.port_mode.addItems(["access", "trunk"])
        self.port_mode.currentTextChanged.connect(self.on_port_mode)
        h4a.addWidget(QLabel("模式:"))
        h4a.addWidget(self.port_mode)
        
        self.port_type = QComboBox()
        self.port_type.addItems(["GigabitEthernet", "Ethernet", "XGigabitEthernet", "FastEthernet"])
        h4a.addWidget(self.port_type)
        v4.addLayout(h4a)
        
        h4b = QHBoxLayout()
        self.port_range = QLineEdit()
        self.port_range.setPlaceholderText("端口范围: 0/0/1-24")
        h4b.addWidget(QLabel("范围:"))
        h4b.addWidget(self.port_range)
        v4.addLayout(h4b)
        
        h4c = QHBoxLayout()
        self.access_vlan = QComboBox()
        self.trunk_vlan = QLineEdit()
        self.trunk_vlan.setPlaceholderText("如: 10,20,30 或 all")
        self.trunk_vlan.setEnabled(False)
        h4c.addWidget(QLabel("Access VLAN:"))
        h4c.addWidget(self.access_vlan)
        h4c.addWidget(QLabel("Trunk VLANs:"))
        h4c.addWidget(self.trunk_vlan)
        v4.addLayout(h4c)
        
        btn_port = QPushButton("添加端口")
        btn_port.clicked.connect(self.add_port)
        v4.addWidget(btn_port)
        
        self.port_table = EditableTableWidget()
        self.port_table.setColumnCount(4)
        self.port_table.setHorizontalHeaderLabels(["类型", "范围", "模式", "VLAN"])
        self.port_table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.port_table.editRequested.connect(lambda r: self.del_port(r))
        self.port_table.deleteRequested.connect(lambda r: self.del_port(r))
        v4.addWidget(self.port_table)
        g4.setLayout(v4)
        cl.addWidget(g4)
        
        # 生成按钮
        h_btn = QHBoxLayout()
        btn_gen = QPushButton("🔨 生成配置")
        btn_gen.clicked.connect(self.generate_config)
        btn_gen.setStyleSheet("QPushButton{background:#4CAF50;color:white;padding:10px;font-weight:bold;}")
        btn_clear = QPushButton("🗑️ 清除所有")
        btn_clear.clicked.connect(self.clear_all)
        h_btn.addWidget(btn_gen)
        h_btn.addWidget(btn_clear)
        cl.addLayout(h_btn)
        
        scroll.setWidget(content)
        layout.addWidget(scroll)
    
    def on_vendor_changed(self, vendor):
        """厂商切换时显示/隐藏WiFi配置"""
        is_wifi = "无线路由器" in vendor
        self.wifi_group.setVisible(is_wifi)

    def init_right_panel(self, layout):
        title = QLabel("配置命令预览")
        title.setAlignment(Qt.AlignCenter)
        title.setStyleSheet("font-weight:bold;font-size:14px;")
        layout.addWidget(title)
        
        self.preview = QTextEdit()
        self.preview.setReadOnly(True)
        self.preview.setFont(QFont("Courier New", 10))
        self.preview.setStyleSheet("QTextEdit{background:black;color:#00FF00;padding:5px;}")
        layout.addWidget(self.preview)
        
        h = QHBoxLayout()
        btn_copy = QPushButton("复制")
        btn_copy.clicked.connect(lambda: QApplication.clipboard().setText(self.preview.toPlainText()))
        btn_export = QPushButton("导出")
        btn_export.clicked.connect(self.export_config)
        btn_import = QPushButton("导入Excel")
        btn_import.clicked.connect(self.import_excel)
        h.addWidget(btn_copy)
        h.addWidget(btn_export)
        h.addWidget(btn_import)
        layout.addLayout(h)
    
    # ===== VLAN =====
    def add_vlan(self):
        dialog = QDialog(self)
        dialog.setWindowTitle("添加VLAN")
        dialog.setFixedSize(400, 280)
        dl = QVBoxLayout(dialog)
        
        eid = QLineEdit()
        eid.setPlaceholderText("VLAN ID")
        ename = QLineEdit()
        ename.setPlaceholderText("名称")
        eip = QLineEdit()
        eip.setPlaceholderText("IP (可选)")
        emask = QLineEdit()
        emask.setPlaceholderText("掩码 (可选)")
        
        dl.addWidget(QLabel("VLAN ID:")); dl.addWidget(eid)
        dl.addWidget(QLabel("名称:")); dl.addWidget(ename)
        dl.addWidget(QLabel("IP:")); dl.addWidget(eip)
        dl.addWidget(QLabel("掩码:")); dl.addWidget(emask)
        
        def save():
            vid = eid.text().strip()
            if not vid:
                return
            self.vlan_configs.append({"id": vid, "name": ename.text().strip(), "desc": "", "ip": eip.text().strip(), "mask": emask.text().strip()})
            self.update_vlan_table()
            self.on_port_mode(self.port_mode.currentText())
            dialog.close()
        
        btn = QPushButton("添加")
        btn.clicked.connect(save)
        dl.addWidget(btn)
        dialog.exec_()
    
    def del_vlan(self, row):
        if 0 <= row < len(self.vlan_configs):
            self.vlan_configs.pop(row)
            self.update_vlan_table()
    
    def update_vlan_table(self):
        self.vlan_table.setRowCount(len(self.vlan_configs))
        for i, v in enumerate(self.vlan_configs):
            self.vlan_table.setItem(i, 0, QTableWidgetItem(v["id"]))
            self.vlan_table.setItem(i, 1, QTableWidgetItem(v.get("name", "")))
            ipmask = f"{v.get('ip','')}/{v.get('mask','')}" if v.get('ip') else ""
            self.vlan_table.setItem(i, 2, QTableWidgetItem(ipmask))
    
    # ===== 端口 =====
    def on_port_mode(self, mode):
        self.access_vlan.setEnabled(mode == "access")
        self.trunk_vlan.setEnabled(mode == "trunk")
        if mode == "access":
            self.access_vlan.clear()
            for v in self.vlan_configs:
                self.access_vlan.addItem(v["id"])
    
    def add_port(self):
        mode = self.port_mode.currentText()
        ptype = self.port_type.currentText()
        prange = self.port_range.text().strip()
        if not prange:
            return
        
        if mode == "access":
            vlan = self.access_vlan.currentText()
            if not vlan:
                return
            vconf = f"VLAN {vlan}"
        else:
            vlan = self.trunk_vlan.text().strip()
            if not vlan:
                return
            vconf = f"允许VLAN {vlan}"
        
        self.port_configs.append({
            "type": ptype, "range": prange, "mode": mode.upper(),
            "vlan_config": vconf,
            "raw": {"mode": mode, "type": ptype, "range": prange, "vlan": vlan}
        })
        self.update_port_table()
        self.port_range.clear()
    
    def del_port(self, row):
        if 0 <= row < len(self.port_configs):
            self.port_configs.pop(row)
            self.update_port_table()
    
    def update_port_table(self):
        self.port_table.setRowCount(len(self.port_configs))
        for i, p in enumerate(self.port_configs):
            self.port_table.setItem(i, 0, QTableWidgetItem(p["type"]))
            self.port_table.setItem(i, 1, QTableWidgetItem(p["range"]))
            self.port_table.setItem(i, 2, QTableWidgetItem(p["mode"]))
            self.port_table.setItem(i, 3, QTableWidgetItem(p["vlan_config"]))
    
    # ===== 生成 =====
    def generate_config(self):
        from core.config_generator import ConfigGenerator
        
        data = {
            "device_name": self.device_name.text().strip(),
            "disable_info_center": self.disable_info.isChecked(),
            "batch_vlan": self.batch_vlan.text().strip(),
            "vlans": self.vlan_configs,
            "ports": self.port_configs,
            "combo_configs": self.combo_configs,
            "isolation_configs": [],
            "console_config": self.console_config,
            "static_routes": self.static_routes,
            "dhcp_pools": self.dhcp_pools,
            "ip_bindings": self.ip_bindings,
        }
        
        vendor = self.vendor_combo.currentText()
        gen = ConfigGenerator(vendor, data)
        lines = gen.generate()
        # 如果是无线路由器，追加WiFi配置
        if "无线路由器" in vendor:
            lines.extend(self._generate_wifi_config(vendor))
        
        self.preview.clear()
        self.preview.append(f"=== {vendor} 交换机配置 ===\n")
        for line in lines:
            self.preview.append(line)
        self.preview.append("\n=== 配置结束 ===")
    
    def _generate_wifi_config(self, vendor):
        """生成无线路由器WiFi配置"""
        lines = []
        lines.append("")
        lines.append("! ========== WiFi配置 ==========")
        
        ssid = self.wifi_ssid.text().strip()
        pwd = self.wifi_password.text().strip()
        channel = self.wifi_channel.currentText()
        band = self.wifi_band.currentText()
        encryption = self.wifi_encryption.currentText()
        hide = self.wifi_hide.isChecked()
        admin_pwd = self.admin_password.text().strip()
        admin_ip = self.admin_ip.text().strip()
        dhcp = self.dhcp_enable.isChecked()
        
        if "华为" in vendor:
            # 华为无线路由器
            lines.append("# 华为无线路由器配置")
            lines.append("system-view")
            if admin_pwd:
                lines.append(f"local-user admin password cipher {admin_pwd}")
            lines.append("wlan")
            if ssid:
                lines.append(f" ssid-profile name {ssid}")
                lines.append(f"  ssid {ssid}")
            if pwd:
                lines.append(f" security-profile name {ssid}_sec")
                lines.append(f"  security {encryption.lower().replace('-','')} aes")
                lines.append(f"  pass-phrase cipher {pwd}")
            if hide:
                lines.append("  ssid-hidden enable")
            lines.append(" quit")
            lines.append(" quit")
            
        elif "华三" in vendor:
            # 华三无线路由器
            lines.append("# 华三无线路由器配置")
            lines.append("system-view")
            lines.append("wlan enable")
            if ssid:
                lines.append(f"wlan service-template {ssid}")
                lines.append(f" ssid {ssid}")
                if hide:
                    lines.append(" beacon ssid-hide")
                if pwd:
                    enc_map = {"WPA2-PSK": "rsn", "WPA3-SAE": "rsn", "WPA2/WPA3混合": "rsn", "WPA-PSK": "wpa"}
                    enc = enc_map.get(encryption, "rsn")
                    lines.append(f" akm mode {enc} psk")
                    lines.append(f" preshared-key pass-phrase cipher {pwd}")
                    lines.append(" cipher-suite ccmp")
                lines.append(" service-template enable")
            lines.append(" quit")
            
        else:
            # 通用无线路由器
            lines.append("# 无线路由器配置")
            if admin_ip:
                lines.append(f"# 管理IP: {admin_ip}")
            if ssid:
                lines.append(f"# SSID: {ssid}")
            if pwd:
                lines.append(f"# WiFi密码: {pwd}")
            lines.append(f"# 加密方式: {encryption}")
            lines.append(f"# 频段: {band}")
            if channel != "自动":
                lines.append(f"# 信道: {channel}")
            lines.append(f"# DHCP: {'启用' if dhcp else '禁用'}")
            if hide:
                lines.append("# SSID广播: 关闭")
        
        return lines

    def clear_all(self):
        self.vlan_configs.clear()
        self.port_configs.clear()
        self.static_routes.clear()
        self.dhcp_pools.clear()
        self.update_vlan_table()
        self.update_port_table()
        self.device_name.clear()
        self.batch_vlan.clear()
        self.preview.clear()
    
    def export_config(self):
        fileName, _ = QFileDialog.getSaveFileName(self, "导出配置", "", "Text (*.txt)")
        if fileName:
            with open(fileName, 'w', encoding='utf-8') as f:
                f.write(self.preview.toPlainText())
    
    def import_excel(self):
        fileName, _ = QFileDialog.getOpenFileName(self, "选择Excel", "", "Excel (*.xlsx *.xls)")
        if not fileName:
            return
        try:
            import openpyxl
            wb = openpyxl.load_workbook(fileName)
            ws = wb.active
            for row in ws.iter_rows(min_row=2, values_only=True):
                if not row[0]:
                    continue
                ptype = row[1] if len(row) > 1 else "GigabitEthernet"
                prange = str(row[2]) if len(row) > 2 else ""
                mode = str(row[3]).lower() if len(row) > 3 else "access"
                vlan = str(row[4]) if len(row) > 4 else "1"
                if not prange:
                    continue
                self.port_configs.append({
                    "type": ptype, "range": prange, "mode": mode.upper(),
                    "vlan_config": f"VLAN {vlan}" if mode == "access" else f"允许VLAN {vlan}",
                    "raw": {"mode": mode, "type": ptype, "range": prange, "vlan": vlan}
                })
            self.update_port_table()
            QMessageBox.information(self, "成功", f"导入 {len(self.port_configs)} 个端口")
        except Exception as e:
            QMessageBox.warning(self, "错误", str(e))