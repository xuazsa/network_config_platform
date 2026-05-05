# core/generators/ruijie_generator.py
"""锐捷交换机配置生成器（与思科类似）"""
from .cisco_generator import CiscoGenerator


class RuijieGenerator(CiscoGenerator):
    """锐捷配置生成器（继承思科，命令基本相同）"""
    
    def gen_device_name(self):
        # 锐捷大部分命令与思科相同
        return super().gen_device_name()
    
    # 如果有差异的方法，可以在这里覆盖
    # 锐捷和思科命令基本一致，直接继承即可
    def gen_batch_vlan(self):
        batch = self.data['batch_vlan']
        if "to" in batch:
            start, end = [x.strip() for x in batch.split("to")]
            return [f"vlan {start}-{end}"]
        return [f"vlan {batch.replace(' ', ',')}"]
    
    def gen_single_vlan(self, vlan):
        lines = [f"vlan {vlan['id']}"]
        if vlan.get('name'):
            lines.append(f" name {vlan['name']}")
        
        if vlan.get('ip') and vlan.get('mask'):
            lines.append(f"interface vlan {vlan['id']}")
            lines.append(f" ip address {vlan['ip']} {vlan['mask']}")
            lines.append(" exit")
        return lines
    
    def gen_port(self, port):
        raw = port['raw']
        lines = [f"interface range {raw['type']} {raw['range']}"]
        if raw['mode'] == 'access':
            lines.append(" switchport mode access")
            lines.append(f" switchport access vlan {raw['vlan']}")
        else:
            lines.append(" switchport mode trunk")
            lines.append(f" switchport trunk allowed vlan {raw['vlan']}")
        lines.append(" exit")
        return lines
    
    def gen_combo(self, combo):
        mode_cmd = "medium-type copper" if "电口" in combo['mode'] else "medium-type fiber"
        return [
            f"interface range {combo['port_range']}",
            f" {mode_cmd}",
            " exit"
        ]
    
    def gen_isolation(self, isolation):
        return [
            f"interface range {isolation['port_range']}",
            " switchport protected",
            " exit"
        ]
    
    def gen_console(self):
        config = self.data['console_config']
        lines = ["line con 0"]
        if config['auth_mode'] == "用户名+密码":
            lines.append(" login local")
            lines.append(f" username {config['username']} password {config['password']}")
        else:
            lines.append(f" password {config['password']}")
            lines.append(" login")
        lines.append(" exit")
        return lines
    
    def gen_static_route(self, route):
        return f"ip route {route['dest_network']} {route['dest_mask']} {route['next_hop']}"
    
    def gen_dhcp_enable(self):
        return ["service dhcp"]
    
    def gen_dhcp_pool(self, pool):
        lines = [
            f"ip dhcp pool {pool['pool_name']}",
            f" network {pool['network']} {pool['mask']}",
            f" default-router {pool['gateway']}",
        ]
        if pool.get('range_start') and pool.get('range_end'):
            lines.append(f" excluded-address {pool['range_start']} {pool['range_end']}")
        if pool.get('dns1'):
            dns = pool['dns1'] + (f" {pool['dns2']}" if pool.get('dns2') else "")
            lines.append(f" dns-server {dns}")
        lines.append(" exit")
        return lines
    
    def gen_ip_binding(self, binding):
        return [
            f"interface {binding['interface']}",
            f" switchport port-security mac-address {binding['mac']}",
            " switchport port-security",
            " exit"
        ]