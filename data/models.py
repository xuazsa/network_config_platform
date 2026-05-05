# switch_config_generator/data/models.py
"""数据模型定义"""
from dataclasses import dataclass, field
from typing import List, Optional

@dataclass
class VlanConfig:
    vlan_id: str
    name: str = ""
    description: str = ""
    ip: str = ""
    mask: str = ""

@dataclass
class PortConfig:
    port_type: str
    port_range: str
    mode: str        # access / trunk
    vlan: str

@dataclass
class StaticRoute:
    dest_network: str
    dest_mask: str
    next_hop: str
    priority: str = "60"

@dataclass
class DhcpPool:
    pool_name: str
    gateway: str
    network: str
    mask: str
    range_start: str
    range_end: str
    interface_type: str
    interface_id: str
    dns1: str = ""
    dns2: str = ""

@dataclass
class IpBinding:
    interface: str
    ip: str
    mac: str

@dataclass 
class ComboConfig:
    port_range: str
    mode: str
    status: str = "已启用"

@dataclass
class IsolationConfig:
    isolation_id: str
    mode: str
    port_range: str

@dataclass
class ConsoleConfig:
    auth_mode: str      # "仅密码" / "用户名+密码"
    password: str
    username: str = ""