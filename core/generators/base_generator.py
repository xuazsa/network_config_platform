# 生成器基类
# core/generators/base_generator.py
"""配置生成器抽象基类"""
from abc import ABC, abstractmethod
from utils.helpers import mask_to_cidr


class BaseGenerator(ABC):
    """所有厂商生成器必须继承此类"""
    
    def __init__(self, config_data):
        """
        Args:
            config_data: dict，包含所有配置数据
                {
                    'device_name': str,
                    'disable_info_center': bool,
                    'batch_vlan': str,
                    'vlans': list,
                    'ports': list,
                    'combo_configs': list,
                    'isolation_configs': list,
                    'console_config': dict/None,
                    'static_routes': list,
                    'dhcp_pools': list,
                    'ip_bindings': list,
                }
        """
        self.data = config_data
    
    # ========== 主入口 ==========
    
    def generate(self):
        """生成完整配置（模板方法）"""
        lines = []
        
        # 信息中心
        if self.data.get('disable_info_center'):
            lines.extend(self.gen_info_center_disable())
        
        # 设备命名
        if self.data.get('device_name'):
            lines.append(self.gen_device_name())
        
        # 批量VLAN
        if self.data.get('batch_vlan'):
            lines.extend(self.gen_batch_vlan())
        
        # 逐个VLAN
        if self.data.get('vlans'):
            lines.append("")
            lines.append("! VLAN详细配置")
            for vlan in self.data['vlans']:
                lines.extend(self.gen_single_vlan(vlan))
        
        # 端口
        if self.data.get('ports'):
            lines.append("")
            lines.append("! 端口配置")
            for port in self.data['ports']:
                lines.extend(self.gen_port(port))
        
        # 光电复用
        if self.data.get('combo_configs'):
            lines.append("")
            lines.append("! 光电复用配置")
            for combo in self.data['combo_configs']:
                lines.extend(self.gen_combo(combo))
        
        # 端口隔离
        if self.data.get('isolation_configs'):
            lines.append("")
            lines.append("! 端口隔离配置")
            for isolation in self.data['isolation_configs']:
                lines.extend(self.gen_isolation(isolation))
        
        # Console密码
        if self.data.get('console_config'):
            lines.append("")
            lines.append("! Console密码配置")
            lines.extend(self.gen_console())
        
        # 静态路由
        if self.data.get('static_routes'):
            lines.append("")
            lines.append("! 静态路由配置")
            for route in self.data['static_routes']:
                lines.append(self.gen_static_route(route))
        
        # DHCP
        if self.data.get('dhcp_pools'):
            lines.append("")
            lines.append("! DHCP配置")
            lines.extend(self.gen_dhcp_enable())
            for pool in self.data['dhcp_pools']:
                lines.extend(self.gen_dhcp_pool(pool))
        
        # IP绑定
        if self.data.get('ip_bindings'):
            lines.append("")
            lines.append("! IP端口绑定配置")
            for binding in self.data['ip_bindings']:
                lines.extend(self.gen_ip_binding(binding))
        
        return lines
    
    # ========== 抽象方法（子类必须实现） ==========
    
    @abstractmethod
    def gen_info_center_disable(self):
        """关闭信息中心"""
        pass
    
    @abstractmethod
    def gen_device_name(self):
        """设备命名"""
        pass
    
    @abstractmethod
    def gen_batch_vlan(self):
        """批量创建VLAN"""
        pass
    
    @abstractmethod
    def gen_single_vlan(self, vlan):
        """单个VLAN配置"""
        pass
    
    @abstractmethod
    def gen_port(self, port):
        """端口配置"""
        pass
    
    @abstractmethod
    def gen_combo(self, combo):
        """光电复用配置"""
        pass
    
    @abstractmethod
    def gen_isolation(self, isolation):
        """端口隔离配置"""
        pass
    
    @abstractmethod
    def gen_console(self):
        """Console密码配置"""
        pass
    
    @abstractmethod
    def gen_static_route(self, route):
        """静态路由"""
        pass
    
    @abstractmethod
    def gen_dhcp_enable(self):
        """DHCP服务启用"""
        pass
    
    @abstractmethod
    def gen_dhcp_pool(self, pool):
        """DHCP Pool配置"""
        pass
    
    @abstractmethod
    def gen_ip_binding(self, binding):
        """IP端口绑定"""
        pass