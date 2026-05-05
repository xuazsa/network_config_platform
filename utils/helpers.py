# switch_config_generator/utils/helpers.py
"""辅助工具函数"""

def mask_to_cidr(mask):
    """将子网掩码转换为CIDR前缀长度
    例如: 255.255.255.0 -> 24
    """
    if not mask:
        return "24"
    try:
        parts = mask.split('.')
        binary = ''.join([bin(int(x))[2:].zfill(8) for x in parts])
        return str(binary.count('1'))
    except:
        return "24"

def cidr_to_mask(cidr):
    """将CIDR前缀长度转换为子网掩码
    例如: 24 -> 255.255.255.0
    """
    try:
        cidr = int(cidr)
        mask = (0xffffffff >> (32 - cidr)) << (32 - cidr)
        return f"{(mask >> 24) & 0xff}.{(mask >> 16) & 0xff}.{(mask >> 8) & 0xff}.{mask & 0xff}"
    except:
        return "255.255.255.0"