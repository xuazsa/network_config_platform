# core/config_generator.py
"""配置生成器控制器（简化版，委托给各厂商生成器）"""
from .generators import get_generator


class ConfigGenerator:
    """配置生成器 - 仅做数据转换和调度"""
    
    def __init__(self, vendor, config_data):
        """
        Args:
            vendor: 厂商名称
            config_data: 原始配置数据字典
        """
        self.vendor = vendor
        self.data = config_data
    
    def generate(self):
        """生成完整配置"""
        generator = get_generator(self.vendor, self.data)
        return generator.generate()