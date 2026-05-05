# 各厂商策略# core/generators/__init__.py
"""厂商生成器工厂"""
from .huawei_generator import HuaweiGenerator
from .h3c_generator import H3CGenerator
from .cisco_generator import CiscoGenerator
from .ruijie_generator import RuijieGenerator


# 厂商名称到生成器类的映射
GENERATOR_MAP = {
    "华为": HuaweiGenerator,
    "华三": H3CGenerator,
    "思科": CiscoGenerator,
    "锐捷": RuijieGenerator,
}


def get_generator(vendor, config_data):
    """根据厂商名称获取对应的生成器实例
    
    Args:
        vendor: 厂商名称
        config_data: 配置数据字典
    
    Returns:
        BaseGenerator 子类实例
    
    Raises:
        ValueError: 不支持的厂商
    """
    generator_class = GENERATOR_MAP.get(vendor)
    if not generator_class:
        raise ValueError(f"不支持的厂商: {vendor}")
    return generator_class(config_data)