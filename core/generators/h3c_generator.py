# 华三# core/generators/h3c_generator.py
"""华三交换机配置生成器"""
from .base_generator import BaseGenerator
from utils.helpers import mask_to_cidr


class H3CGenerator(BaseGenerator):
    """华三配置生成器"""
    
    def gen_info_center_disable(self):
        return ["undo info-center enable"]
    
    def gen_device_name(self):
        return f"sysname {self.data['device_name']}"
    
    def gen_batch_vlan(self):
        batch = self.data['batch_vlan']
        if "to" in batch:
            start, end = [x.strip() for x in batch.split("to")]
            return [f"vlan {start} to {end}"]
        return [f"vlan {batch}"]
    
    def gen_single_vlan(self, vlan):
        lines = [f"vlan {vlan['id']}"]
        if vlan.get('name'):
            lines.append(f" name {vlan['name']}")
        elif vlan.get('desc'):
            lines.append(f" description {vlan['desc']}")
        
        if vlan.get('ip') and vlan.get('mask'):
            lines.append(f"interface Vlan-interface{vlan['id']}")
            lines.append(f" ip address {vlan['ip']} {vlan['mask']}")
            lines.append(" quit")
        return lines
    
    def gen_port(self, port):
        raw = port['raw']
        lines = [f"interface {raw['type']} {raw['range']}"]
        if raw['mode'] == 'access':
            lines.append(" port link-type access")
            lines.append(f" port access vlan {raw['vlan']}")
        else:
            lines.append(" port link-type trunk")
            lines.append(f" port trunk permit vlan {raw['vlan']}")
        lines.append(" quit")
        return lines
    
    def gen_combo(self, combo):
        mode_cmd = "combo enable copper" if "电口" in combo['mode'] else "combo enable fiber"
        return [
            f"interface {combo['port_range']}",
            f" {mode_cmd}",
            " quit"
        ]
    
    def gen_isolation(self, isolation):
        mode = "l2" if isolation['mode'] == "二层隔离" else "all"
        return [
            f"interface {isolation['port_range']}",
            f" port-isolate enable group {isolation.get('isolation_id', '1')}",
            f" port-isolate mode {mode}",
            " quit"
        ]
    
    def gen_console(self):
        config = self.data['console_config']
        lines = ["user-interface con 0"]
        if config['auth_mode'] == "用户名+密码":
            lines.append(" authentication-mode scheme")
            lines.append(f" local-user {config['username']} password cipher {config['password']}")
            lines.append(f" local-user {config['username']} service-type terminal")
        else:
            lines.append(" authentication-mode password")
            lines.append(f" set authentication password cipher {config['password']}")
        lines.append(" quit")
        return lines
    
    def gen_static_route(self, route):
        cidr = mask_to_cidr(route['dest_mask'])
        priority = route.get('priority', '60')
        return f"ip route-static {route['dest_network']} {cidr} {route['next_hop']} preference {priority}"
    
    def gen_dhcp_enable(self):
        return ["dhcp enable"]
    
    def gen_dhcp_pool(self, pool):
        lines = [
            f"dhcp server ip-pool {pool['pool_name']}",
            f" gateway-list {pool['gateway']}",
            f" network {pool['network']} mask {pool['mask']}",
        ]
        if pool.get('range_start') and pool.get('range_end'):
            lines.append(f" forbidden-ip {pool['range_start']} to {pool['range_end']}")
        if pool.get('dns1'):
            dns = pool['dns1'] + (f" {pool['dns2']}" if pool.get('dns2') else "")
            lines.append(f" dns-list {dns}")
        lines.append(" quit")
        
        if pool.get('interface_id'):
            prefix = "Vlan-interface" if pool.get('interface_type') == "VLAN接口" else ""
            lines.append(f"interface {prefix}{pool['interface_id']}")
            lines.append(" dhcp select server")
            lines.append(" quit")
        return lines
    
    def gen_ip_binding(self, binding):
        return [
            f"interface {binding['interface']}",
            f" mac-address static {binding['mac']} ip-address {binding['ip']}",
            " quit"
        ]