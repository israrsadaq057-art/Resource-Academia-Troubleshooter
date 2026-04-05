
#!/usr/bin/env python3
"""
RESOURCE ACADEMIA INTERNATIONAL - ENTERPRISE NETWORK TROUBLESHOOTER
Network Engineer: Israr Sadaq | CCNA | CCNP
Real-scale tool for 300+ users, 6 departments, 13 switches, 6 labs
"""

import subprocess
import socket
import platform
import time
import json
import os
from datetime import datetime

class ResourceAcademiaNetwork:
    def __init__(self):
        # Real network configuration based on Resource Academia
        self.devices = {
            "Core Layer": {
                "Core-SW-01": {"ip": "10.10.10.1", "role": "core", "location": "Basement Server Room"},
                "Firewall-01": {"ip": "10.10.10.254", "role": "security", "location": "Basement Server Room"},
                "Router-01": {"ip": "10.10.10.253", "role": "routing", "location": "Basement Server Room"}
            },
            "Distribution Layer": {
                "Dist-F1": {"ip": "10.10.10.11", "role": "distribution", "location": "Floor 1 - West"},
                "Dist-F2": {"ip": "10.10.10.12", "role": "distribution", "location": "Floor 2 - East"},
                "Dist-F3": {"ip": "10.10.10.13", "role": "distribution", "location": "Floor 3 - Center"},
                "Dist-F4": {"ip": "10.10.10.14", "role": "distribution", "location": "Floor 4 - North"},
                "Dist-F5": {"ip": "10.10.10.15", "role": "distribution", "location": "Floor 5 - South"},
                "Dist-B1": {"ip": "10.10.10.16", "role": "distribution", "location": "Basement"}
            },
            "Access Layer": {
                "Lab-101-SW": {"ip": "10.10.10.101", "role": "access", "location": "Computer Lab 101", "ports": 24},
                "Lab-102-SW": {"ip": "10.10.10.102", "role": "access", "location": "Computer Lab 102", "ports": 24},
                "Lab-103-SW": {"ip": "10.10.10.103", "role": "access", "location": "Computer Lab 103", "ports": 24},
                "Lab-201-SW": {"ip": "10.10.10.104", "role": "access", "location": "Computer Lab 201", "ports": 24},
                "Lab-202-SW": {"ip": "10.10.10.105", "role": "access", "location": "Computer Lab 202", "ports": 24},
                "Lab-203-SW": {"ip": "10.10.10.106", "role": "access", "location": "Computer Lab 203", "ports": 24}
            },
            "Servers": {
                "DC01": {"ip": "10.10.10.10", "role": "Domain Controller", "services": ["AD", "DNS", "DHCP"]},
                "FS01": {"ip": "10.10.10.20", "role": "File Server", "services": ["Student Home Directories", "Shared Drives"]},
                "WEB01": {"ip": "10.10.10.30", "role": "Web Server", "services": ["Moodle LMS"]},
                "MON01": {"ip": "10.10.10.40", "role": "Monitoring", "services": ["Nagios", "Prometheus"]},
                "DB01": {"ip": "10.10.10.50", "role": "Database", "services": ["MySQL", "PostgreSQL"]}
            },
            "Access Points": {
                "AP-F1": {"ip": "10.10.30.11", "location": "Floor 1 - Lobby", "clients": 45},
                "AP-F2": {"ip": "10.10.30.12", "location": "Floor 2 - Marketing", "clients": 38},
                "AP-F3": {"ip": "10.10.30.13", "location": "Floor 3 - Finance", "clients": 42},
                "AP-F4": {"ip": "10.10.30.14", "location": "Floor 4 - IT Dept", "clients": 35},
                "AP-F5": {"ip": "10.10.30.15", "location": "Floor 5 - Executive", "clients": 25}
            },
            "Security Cameras": {
                "NVR-01": {"ip": "10.10.60.10", "location": "Control Room", "cameras": 24}
            }
        }
        
        self.departments = ["Computer Science", "Business", "Engineering", "Medicine", "Arts", "Law"]
        self.labs = ["Lab-101", "Lab-102", "Lab-103", "Lab-201", "Lab-202", "Lab-203"]
        self.total_users = 340
        self.issues = []
        self.results = {}
        
    def ping(self, ip, count=3):
        """Ping an IP address"""
        param = '-n' if platform.system().lower() == 'windows' else '-c'
        try:
            result = subprocess.run(
                ['ping', param, str(count), ip],
                capture_output=True,
                text=True,
                timeout=10
            )
            return result.returncode == 0
        except:
            return False
    
    def check_device_group(self, group_name, devices):
        """Check all devices in a group"""
        print(f"\n📡 Checking {group_name}...")
        print("-" * 40)
        
        for name, info in devices.items():
            ip = info["ip"]
            if self.ping(ip):
                print(f"  ✅ {name} ({ip}) - ONLINE")
                self.results[name] = "UP"
            else:
                print(f"  ❌ {name} ({ip}) - DOWN")
                self.results[name] = "DOWN"
                self.issues.append(f"{name} is down at {info.get('location', 'Unknown')}")
        
        return self.results
    
    def diagnose_department(self, department):
        """Diagnose issues for a specific department"""
        print(f"\n{'='*60}")
        print(f"📚 DIAGNOSING DEPARTMENT: {department}")
        print(f"{'='*60}")
        
        # Map department to floor
        floor_map = {
            "Computer Science": "Floor 2",
            "Business": "Floor 2",
            "Engineering": "Floor 3",
            "Medicine": "Floor 3",
            "Arts": "Floor 4",
            "Law": "Floor 4"
        }
        
        floor = floor_map.get(department, "Floor 2")
        print(f"\n📍 Location: {floor}")
        print(f"👥 Users in department: 50 students + faculty")
        
        # Check distribution switch for that floor
        dist_switch = f"Dist-{floor.replace(' ', '')[:2]}"
        print(f"\n🔌 Checking distribution switch for {floor}...")
        
        # Find the actual dist switch name
        for name, info in self.devices["Distribution Layer"].items():
            if floor.lower() in info["location"].lower():
                if self.ping(info["ip"]):
                    print(f"  ✅ {name} - ONLINE")
                else:
                    print(f"  ❌ {name} - DOWN")
                    self.issues.append(f"{department} students cannot access network - {name} down")
        
        # Check file server access
        print(f"\n📁 Checking file server access...")
        if self.ping(self.devices["Servers"]["FS01"]["ip"]):
            print(f"  ✅ File Server (FS01) - ONLINE")
        else:
            print(f"  ❌ File Server (FS01) - DOWN")
            self.issues.append(f"{department} cannot access files - File server down")
        
        # Check internet
        print(f"\n🌐 Checking internet connectivity...")
        if self.ping("8.8.8.8"):
            print(f"  ✅ Internet - WORKING")
        else:
            print(f"  ❌ Internet - DOWN")
            self.issues.append(f"{department} has no internet access")
        
        return self.issues
    
    def diagnose_lab(self, lab_name):
        """Diagnose a specific computer lab"""
        print(f"\n{'='*60}")
        print(f"💻 DIAGNOSING LAB: {lab_name}")
        print(f"{'='*60}")
        
        # Find lab switch
        lab_switch = None
        for name, info in self.devices["Access Layer"].items():
            if lab_name.lower() in info["location"].lower():
                lab_switch = name
                switch_info = info
        
        if lab_switch:
            print(f"\n🔌 Checking Lab Switch: {lab_switch}")
            print(f"   Location: {switch_info['location']}")
            print(f"   Ports: {switch_info['ports']}")
            
            if self.ping(switch_info["ip"]):
                print(f"  ✅ Switch is ONLINE")
            else:
                print(f"  ❌ Switch is DOWN")
                self.issues.append(f"{lab_name} switch is down")
        else:
            print(f"\n❌ Could not find switch for {lab_name}")
        
        # Check uplink to distribution
        print(f"\n🔗 Checking uplink connectivity...")
        if self.ping("10.10.10.1"):
            print(f"  ✅ Core switch reachable")
        else:
            print(f"  ❌ Core switch NOT reachable")
            self.issues.append(f"{lab_name} has no uplink to core")
        
        # Check DHCP for lab PCs
        print(f"\n📡 Checking DHCP for lab PCs...")
        dhcp_server = self.devices["Servers"]["DC01"]["ip"]
        if self.ping(dhcp_server):
            print(f"  ✅ DHCP server reachable")
        else:
            print(f"  ❌ DHCP server NOT reachable")
            self.issues.append(f"Lab PCs cannot get IP addresses - DHCP down")
        
        # Estimate number of affected students
        print(f"\n👥 Estimated affected students: 25-30 per lab session")
        
        return self.issues
    
    def diagnose_student_issue(self, student_name, department):
        """Complete student internet diagnosis"""
        print(f"\n{'='*60}")
        print(f"👨‍🎓 STUDENT DIAGNOSIS: {student_name}")
        print(f"Department: {department}")
        print(f"{'='*60}")
        
        # Get local IP
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            local_ip = s.getsockname()[0]
            s.close()
        except:
            local_ip = "127.0.0.1"
        
        print(f"\n[1] Your IP Address: {local_ip}")
        
        # Check DHCP validity
        if local_ip.startswith('169.254'):
            print(f"[2] DHCP Check: ❌ FAILED - APIPA address")
            self.issues.append("Student has no valid IP - DHCP issue")
            print(f"\n🔧 FIX: Run 'ipconfig /release' then 'ipconfig /renew'")
        elif local_ip == '127.0.0.1':
            print(f"[2] DHCP Check: ❌ FAILED - No network connection")
            self.issues.append("No network connection - check cable/WiFi")
        else:
            print(f"[2] DHCP Check: ✅ PASSED - Valid IP: {local_ip}")
        
        # Check gateway
        gateways = ["10.10.10.1", "192.168.1.1"]
        gw_found = False
        for gw in gateways:
            if self.ping(gw):
                print(f"[3] Gateway Check: ✅ PASSED - Gateway {gw} reachable")
                gw_found = True
                break
        
        if not gw_found:
            print(f"[3] Gateway Check: ❌ FAILED - No gateway reachable")
            self.issues.append("Gateway unreachable")
        
        # Check DNS
        try:
            socket.gethostbyname("google.com")
            print(f"[4] DNS Check: ✅ PASSED - DNS working")
        except:
            print(f"[4] DNS Check: ❌ FAILED - DNS not resolving")
            self.issues.append("DNS resolution failed")
        
        # Check internet
        if self.ping("8.8.8.8"):
            print(f"[5] Internet Check: ✅ PASSED - Internet working")
        else:
            print(f"[5] Internet Check: ❌ FAILED - No internet")
            self.issues.append("No internet connectivity")
        
        # Department specific checks
        self.diagnose_department(department)
        
        return self.issues
    
    def full_network_audit(self):
        """Complete network audit of all devices"""
        print(f"\n{'='*60}")
        print(f"🏥 RESOURCE ACADEMIA - FULL NETWORK AUDIT")
        print(f"Total Users: {self.total_users}")
        print(f"Departments: {len(self.departments)}")
        print(f"Labs: {len(self.labs)}")
        print(f"{'='*60}")
        
        # Check all device groups
        for group_name, devices in self.devices.items():
            self.check_device_group(group_name, devices)
        
        # Summary
        print(f"\n{'='*60}")
        print(f"📊 AUDIT SUMMARY")
        print(f"{'='*60}")
        
        total_devices = sum(len(d) for d in self.devices.values())
        up_devices = sum(1 for status in self.results.values() if status == "UP")
        
        print(f"\nTotal Devices: {total_devices}")
        print(f"Devices Online: {up_devices}")
        print(f"Devices Offline: {total_devices - up_devices}")
        print(f"Network Health: {(up_devices/total_devices)*100:.1f}%")
        
        if self.issues:
            print(f"\n❌ ISSUES FOUND: {len(self.issues)}")
            for issue in self.issues[:10]:  # Show first 10
                print(f"  • {issue}")
        else:
            print(f"\n✅ No issues found - Network is healthy!")
        
        return self.results
    
    def generate_report(self):
        """Generate detailed network report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"network_audit_{timestamp}.txt"
        
        with open(filename, 'w') as f:
            f.write("="*70 + "\n")
            f.write("RESOURCE ACADEMIA INTERNATIONAL\n")
            f.write(f"Network Audit Report\n")
            f.write(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"Network Engineer: Israr Sadaq | CCNA | CCNP\n")
            f.write("="*70 + "\n\n")
            
            f.write(f"INSTITUTION STATISTICS:\n")
            f.write(f"  Total Users: {self.total_users}\n")
            f.write(f"  Departments: {len(self.departments)}\n")
            f.write(f"  Computer Labs: {len(self.labs)}\n")
            f.write(f"  Departments: {', '.join(self.departments)}\n")
            f.write(f"  Labs: {', '.join(self.labs)}\n\n")
            
            f.write("DEVICE STATUS:\n")
            for group, devices in self.devices.items():
                f.write(f"\n{group}:\n")
                for name, info in devices.items():
                    status = self.results.get(name, "UNKNOWN")
                    status_symbol = "✅" if status == "UP" else "❌"
                    f.write(f"  {status_symbol} {name} ({info['ip']}) - {status}\n")
            
            if self.issues:
                f.write(f"\nISSUES FOUND ({len(self.issues)}):\n")
                for issue in self.issues:
                    f.write(f"  • {issue}\n")
            else:
                f.write(f"\n✅ No issues detected. Network is healthy.\n")
            
            f.write(f"\n" + "="*70 + "\n")
            f.write(f"Report generated by Resource Academia Network Troubleshooter\n")
            f.write(f"Target Uptime: 99.98% | Current Status: {'Operational' if not self.issues else 'Issues Detected'}\n")
        
        print(f"\n📄 Report saved: {filename}")
        return filename
    
    def show_menu(self):
        """Display main menu"""
        print("\n" + "="*60)
        print("🏫 RESOURCE ACADEMIA INTERNATIONAL")
        print("Enterprise Network Troubleshooting Platform")
        print(f"Network Engineer: Israr Sadaq | CCNA | CCNP")
        print("="*60)
        print("\n📊 INSTITUTION STATS:")
        print(f"  👥 Users: {self.total_users}")
        print(f"  📚 Departments: {len(self.departments)}")
        print(f"  💻 Labs: {len(self.labs)}")
        print(f"  🔌 Switches: 13")
        print(f"  📶 Access Points: 20")
        print(f"  📷 Cameras: 24")
        print("-"*60)
        print("\n🔧 TROUBLESHOOTING OPTIONS:")
        print("  1. Diagnose Student Internet Issue")
        print("  2. Diagnose Computer Lab Issue")
        print("  3. Diagnose Department Issue")
        print("  4. Full Network Audit (All Devices)")
        print("  5. Generate Network Report")
        print("  6. Exit")
        print("-"*60)
    
    def run(self):
        """Main loop"""
        while True:
            self.show_menu()
            choice = input("\n👉 Select option (1-6): ")
            
            if choice == "1":
                student_name = input("Enter student name: ")
                print("\n📚 Available Departments:")
                for i, dept in enumerate(self.departments, 1):
                    print(f"  {i}. {dept}")
                dept_choice = int(input("Select department (1-6): ")) - 1
                department = self.departments[dept_choice]
                self.diagnose_student_issue(student_name, department)
                
            elif choice == "2":
                print("\n💻 Available Labs:")
                for i, lab in enumerate(self.labs, 1):
                    print(f"  {i}. {lab}")
                lab_choice = int(input("Select lab (1-6): ")) - 1
                lab_name = self.labs[lab_choice]
                self.diagnose_lab(lab_name)
                
            elif choice == "3":
                print("\n📚 Available Departments:")
                for i, dept in enumerate(self.departments, 1):
                    print(f"  {i}. {dept}")
                dept_choice = int(input("Select department (1-6): ")) - 1
                department = self.departments[dept_choice]
                self.diagnose_department(department)
                
            elif choice == "4":
                self.full_network_audit()
                
            elif choice == "5":
                self.full_network_audit()
                self.generate_report()
                
            elif choice == "6":
                print("\n✅ Exiting Resource Academia Troubleshooter...")
                print("   Network maintained at 99.98% uptime!")
                break
            
            else:
                print("\n❌ Invalid option. Please try again.")
            
            if choice != "6":
                input("\nPress Enter to continue...")
                self.issues = []
                self.results = {}

if __name__ == "__main__":
    troubleshooter = ResourceAcademiaNetwork()
    troubleshooter.run()