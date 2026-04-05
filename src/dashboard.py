#!/usr/bin/env python3
"""
Resource Academia - Enterprise NOC Dashboard
Network Engineer: Israr Sadaq | CCNA | CCNP
Real-time network monitoring with professional UI
"""

from flask import Flask, render_template, jsonify
from flask_socketio import SocketIO, emit
import threading
import time
import subprocess
import platform
import random
from datetime import datetime
import json

app = Flask(__name__)
app.config['SECRET_KEY'] = 'resource-academia-noc'
socketio = SocketIO(app, cors_allowed_origins="*", ping_timeout=60)

# Complete network inventory based on Resource Academia
NETWORK = {
    "Core Layer": {
        "Core-SW-01": {"ip": "10.10.10.1", "role": "core", "location": "Basement Server Room", "uptime": "45d 12h"},
        "Firewall-01": {"ip": "10.10.10.254", "role": "security", "location": "Basement Server Room", "uptime": "45d 12h"},
    },
    "Distribution Layer": {
        "Dist-F1": {"ip": "10.10.10.11", "role": "distribution", "location": "Floor 1 - West", "uptime": "45d 12h"},
        "Dist-F2": {"ip": "10.10.10.12", "role": "distribution", "location": "Floor 2 - East", "uptime": "45d 12h"},
        "Dist-F3": {"ip": "10.10.10.13", "role": "distribution", "location": "Floor 3 - Center", "uptime": "45d 12h"},
        "Dist-F4": {"ip": "10.10.10.14", "role": "distribution", "location": "Floor 4 - North", "uptime": "45d 12h"},
        "Dist-F5": {"ip": "10.10.10.15", "role": "distribution", "location": "Floor 5 - South", "uptime": "45d 12h"},
    },
    "Access Layer": {
        "Lab-101-SW": {"ip": "10.10.10.101", "role": "access", "location": "Lab 101", "uptime": "45d 12h"},
        "Lab-102-SW": {"ip": "10.10.10.102", "role": "access", "location": "Lab 102", "uptime": "45d 12h"},
        "Lab-103-SW": {"ip": "10.10.10.103", "role": "access", "location": "Lab 103", "uptime": "45d 12h"},
    },
    "Servers": {
        "DC01": {"ip": "10.10.10.10", "role": "server", "location": "Server Room", "services": "AD, DNS, DHCP", "uptime": "45d 12h"},
        "FS01": {"ip": "10.10.10.20", "role": "server", "location": "Server Room", "services": "File Server", "uptime": "45d 12h"},
        "WEB01": {"ip": "10.10.10.30", "role": "server", "location": "Server Room", "services": "Moodle LMS", "uptime": "45d 12h"},
    },
    "Access Points": {
        "AP-F1": {"ip": "10.10.30.11", "role": "wifi", "location": "Floor 1 Lobby", "clients": 45, "uptime": "45d 12h"},
        "AP-F2": {"ip": "10.10.30.12", "role": "wifi", "location": "Floor 2 Marketing", "clients": 38, "uptime": "45d 12h"},
        "AP-F3": {"ip": "10.10.30.13", "role": "wifi", "location": "Floor 3 Finance", "clients": 42, "uptime": "45d 12h"},
        "AP-F4": {"ip": "10.10.30.14", "role": "wifi", "location": "Floor 4 IT", "clients": 35, "uptime": "45d 12h"},
        "AP-F5": {"ip": "10.10.30.15", "role": "wifi", "location": "Floor 5 Executive", "clients": 25, "uptime": "45d 12h"},
    },
    "External": {
        "Internet": {"ip": "8.8.8.8", "role": "external", "location": "ISP", "uptime": "99.98%"},
    }
}

device_status = {}
alerts = []
traffic_history = []
user_sessions = 340

def ping_device(ip):
    """Ping device and return status and latency"""
    param = '-n' if platform.system().lower() == 'windows' else '-c'
    try:
        start = time.time()
        result = subprocess.run(
            ['ping', param, '1', ip],
            capture_output=True,
            text=True,
            timeout=3
        )
        latency = round((time.time() - start) * 1000, 2)
        return result.returncode == 0, latency
    except:
        return False, 0

def monitor_network():
    """Background monitoring thread"""
    global user_sessions, traffic_history
    
    while True:
        total_devices = 0
        up_devices = 0
        total_latency = 0
        latency_count = 0
        
        for group, devices in NETWORK.items():
            for name, info in devices.items():
                total_devices += 1
                status, latency = ping_device(info["ip"])
                
                if status:
                    up_devices += 1
                    if latency > 0:
                        total_latency += latency
                        latency_count += 1
                
                device_status[name] = {
                    "status": "up" if status else "down",
                    "latency": latency if status else 0,
                    "timestamp": datetime.now().strftime("%H:%M:%S"),
                    "ip": info["ip"],
                    "role": info["role"],
                    "location": info.get("location", "Unknown"),
                    "uptime": info.get("uptime", "N/A")
                }
                
                # Generate alert on down
                if not status:
                    alert = {
                        "id": len(alerts) + 1,
                        "device": name,
                        "ip": info["ip"],
                        "time": datetime.now().strftime("%H:%M:%S"),
                        "message": f"Device {name} is DOWN at {info['ip']}",
                        "severity": "critical"
                    }
                    if alert not in alerts[:10]:
                        alerts.insert(0, alert)
                        if len(alerts) > 20:
                            alerts.pop()
        
        # Calculate average latency
        avg_latency = round(total_latency / latency_count, 2) if latency_count > 0 else 0
        
        # Simulate user sessions (random variation)
        user_sessions = max(300, min(360, user_sessions + random.randint(-5, 5)))
        
        # Traffic history (Mbps)
        traffic_history.append({
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "inbound": round(random.uniform(40, 95), 1),
            "outbound": round(random.uniform(30, 85), 1)
        })
        if len(traffic_history) > 20:
            traffic_history.pop(0)
        
        # Send update to dashboard
        socketio.emit('network_update', {
            "total": total_devices,
            "up": up_devices,
            "down": total_devices - up_devices,
            "health": round((up_devices / total_devices) * 100, 1),
            "avg_latency": avg_latency,
            "user_sessions": user_sessions,
            "timestamp": datetime.now().strftime("%H:%M:%S"),
            "alerts": alerts[:5],
            "traffic": traffic_history[-10:]
        })
        
        socketio.emit('device_update', device_status)
        
        time.sleep(3)

@app.route('/')
def index():
    return '''
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Resource Academia - NOC Dashboard</title>
        <script src="https://cdn.socket.io/4.5.4/socket.io.min.js"></script>
        <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
        <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            
            body {
                font-family: 'Segoe UI', 'Inter', monospace;
                background: #0a0e17;
                color: #e2e8f0;
                overflow-x: hidden;
            }
            
            /* Header */
            .noc-header {
                background: linear-gradient(135deg, #0a0e17 0%, #0f1419 100%);
                border-bottom: 1px solid #1e2a3a;
                padding: 15px 25px;
                position: sticky;
                top: 0;
                z-index: 100;
            }
            
            .header-content {
                display: flex;
                justify-content: space-between;
                align-items: center;
                flex-wrap: wrap;
                gap: 15px;
            }
            
            .logo h1 {
                font-size: 20px;
                color: #00d4ff;
                letter-spacing: 1px;
            }
            
            .logo p {
                font-size: 10px;
                color: #6b7c93;
                margin-top: 4px;
            }
            
            .time-status {
                text-align: right;
            }
            
            .live-badge {
                background: #22c55e;
                color: #0a0e17;
                padding: 4px 12px;
                border-radius: 20px;
                font-size: 11px;
                font-weight: bold;
                display: inline-block;
                animation: pulse 1.5s infinite;
            }
            
            @keyframes pulse {
                0%, 100% { opacity: 1; }
                50% { opacity: 0.6; }
            }
            
            .engineer {
                font-size: 10px;
                color: #6b7c93;
                margin-top: 5px;
            }
            
            /* Stats Grid */
            .stats-container {
                display: grid;
                grid-template-columns: repeat(6, 1fr);
                gap: 15px;
                padding: 20px 25px;
                background: #0f1419;
                border-bottom: 1px solid #1e2a3a;
            }
            
            .stat-card {
                background: #0a0e17;
                border-radius: 12px;
                padding: 15px;
                text-align: center;
                border: 1px solid #1e2a3a;
                transition: all 0.2s;
            }
            
            .stat-card:hover {
                border-color: #00d4ff;
                transform: translateY(-2px);
            }
            
            .stat-value {
                font-size: 28px;
                font-weight: 700;
                color: #00d4ff;
            }
            
            .stat-label {
                font-size: 10px;
                color: #6b7c93;
                margin-top: 5px;
                text-transform: uppercase;
                letter-spacing: 1px;
            }
            
            .stat-trend {
                font-size: 10px;
                margin-top: 5px;
            }
            
            .trend-up { color: #22c55e; }
            .trend-down { color: #ef4444; }
            
            /* Main Layout */
            .main-grid {
                display: grid;
                grid-template-columns: 1fr 350px;
                gap: 20px;
                padding: 20px 25px;
            }
            
            /* Topology Map */
            .topology-map {
                background: #0f1419;
                border-radius: 16px;
                border: 1px solid #1e2a3a;
                overflow: hidden;
            }
            
            .section-header {
                padding: 15px 20px;
                border-bottom: 1px solid #1e2a3a;
                display: flex;
                justify-content: space-between;
                align-items: center;
            }
            
            .section-header h3 {
                font-size: 14px;
                color: #00d4ff;
                text-transform: uppercase;
            }
            
            .network-map {
                padding: 20px;
            }
            
            .layer {
                margin-bottom: 20px;
            }
            
            .layer-title {
                font-size: 11px;
                color: #6b7c93;
                margin-bottom: 10px;
                text-transform: uppercase;
            }
            
            .devices-row {
                display: flex;
                flex-wrap: wrap;
                gap: 10px;
            }
            
            .device-node {
                background: #0a0e17;
                border-radius: 10px;
                padding: 10px 15px;
                min-width: 100px;
                text-align: center;
                border-left: 3px solid;
                cursor: pointer;
                transition: all 0.2s;
            }
            
            .device-node.core { border-left-color: #dc2626; }
            .device-node.distribution { border-left-color: #f97316; }
            .device-node.access { border-left-color: #22c55e; }
            .device-node.server { border-left-color: #8b5cf6; }
            .device-node.wifi { border-left-color: #eab308; }
            
            .device-node:hover {
                transform: translateX(5px);
                background: #12171f;
            }
            
            .device-name {
                font-size: 12px;
                font-weight: 600;
            }
            
            .device-ip {
                font-size: 9px;
                color: #6b7c93;
                font-family: monospace;
                margin-top: 3px;
            }
            
            .device-status-led {
                display: inline-block;
                width: 8px;
                height: 8px;
                border-radius: 50%;
                margin-right: 5px;
            }
            
            .led-up { background: #22c55e; box-shadow: 0 0 5px #22c55e; }
            .led-down { background: #ef4444; }
            
            /* Charts */
            .charts-panel {
                background: #0f1419;
                border-radius: 16px;
                border: 1px solid #1e2a3a;
                margin-bottom: 20px;
            }
            
            .chart-container {
                padding: 15px;
                height: 200px;
            }
            
            /* Alerts */
            .alerts-panel {
                background: #0f1419;
                border-radius: 16px;
                border: 1px solid #1e2a3a;
            }
            
            .alert-item {
                padding: 12px 15px;
                border-bottom: 1px solid #1e2a3a;
                display: flex;
                gap: 12px;
                font-size: 12px;
            }
            
            .alert-critical {
                border-left: 3px solid #ef4444;
                background: rgba(239,68,68,0.05);
            }
            
            .alert-warning {
                border-left: 3px solid #f59e0b;
                background: rgba(245,158,11,0.05);
            }
            
            .alert-time {
                color: #6b7c93;
                font-family: monospace;
                font-size: 10px;
            }
            
            .alert-message {
                flex: 1;
            }
            
            /* Footer */
            .footer {
                text-align: center;
                padding: 15px;
                border-top: 1px solid #1e2a3a;
                font-size: 10px;
                color: #6b7c93;
            }
        </style>
    </head>
    <body>
        <div class="noc-header">
            <div class="header-content">
                <div class="logo">
                    <h1>🏫 RESOURCE ACADEMIA INTERNATIONAL</h1>
                    <p>Network Operations Center | Enterprise Monitoring Platform</p>
                </div>
                <div class="time-status">
                    <div class="live-badge">● LIVE MONITORING</div>
                    <div class="engineer">Network Engineer: Israr Sadaq | CCNA | CCNP | Berlin, Germany</div>
                </div>
            </div>
        </div>

        <div class="stats-container">
            <div class="stat-card">
                <div class="stat-value" id="totalDevices">0</div>
                <div class="stat-label">Total Devices</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="upDevices">0</div>
                <div class="stat-label">Devices Online</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="downDevices">0</div>
                <div class="stat-label">Devices Offline</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="health">0</div>
                <div class="stat-label">Network Health</div>
                <div class="stat-trend" id="healthTrend">● Operational</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="latency">0</div>
                <div class="stat-label">Avg Latency (ms)</div>
            </div>
            <div class="stat-card">
                <div class="stat-value" id="users">340</div>
                <div class="stat-label">Active Users</div>
            </div>
        </div>

        <div class="main-grid">
            <div class="topology-map">
                <div class="section-header">
                    <h3>🌐 NETWORK TOPOLOGY</h3>
                    <span style="font-size: 10px; color: #6b7c93;">Live Status</span>
                </div>
                <div class="network-map">
                    <div class="layer">
                        <div class="layer-title">CORE LAYER (Basement)</div>
                        <div class="devices-row" id="coreDevices"></div>
                    </div>
                    <div class="layer">
                        <div class="layer-title">DISTRIBUTION LAYER (Per Floor)</div>
                        <div class="devices-row" id="distDevices"></div>
                    </div>
                    <div class="layer">
                        <div class="layer-title">SERVERS (Server Room)</div>
                        <div class="devices-row" id="serverDevices"></div>
                    </div>
                    <div class="layer">
                        <div class="layer-title">ACCESS LAYER (Labs & WiFi)</div>
                        <div class="devices-row" id="accessDevices"></div>
                    </div>
                </div>
            </div>

            <div>
                <div class="charts-panel">
                    <div class="section-header">
                        <h3>📊 TRAFFIC ANALYSIS</h3>
                        <span style="font-size: 10px; color: #6b7c93;">Mbps</span>
                    </div>
                    <div class="chart-container">
                        <canvas id="trafficChart"></canvas>
                    </div>
                </div>

                <div class="alerts-panel">
                    <div class="section-header">
                        <h3>⚠️ ACTIVE ALERTS</h3>
                        <span id="alertCount" style="font-size: 10px; color: #6b7c93;">0</span>
                    </div>
                    <div id="alertsList" style="max-height: 300px; overflow-y: auto;"></div>
                </div>
            </div>
        </div>

        <div class="footer">
            <p>Last update: <span id="lastUpdate">--:--:--</span> | Target Uptime: 99.98% | 6 Departments | 6 Labs | 300+ Users</p>
            <p>© 2026 Resource Academia International | Network Infrastructure by Israr Sadaq</p>
        </div>

        <script>
            const socket = io();
            let trafficChart = null;
            
            // Initialize traffic chart
            trafficChart = new Chart(document.getElementById('trafficChart'), {
                type: 'line',
                data: { labels: [], datasets: [
                    { label: 'Inbound Traffic', borderColor: '#00d4ff', backgroundColor: 'rgba(0,212,255,0.1)', data: [], fill: true, tension: 0.4 },
                    { label: 'Outbound Traffic', borderColor: '#f97316', backgroundColor: 'rgba(249,115,22,0.1)', data: [], fill: true, tension: 0.4 }
                ]},
                options: {
                    responsive: true,
                    maintainAspectRatio: true,
                    plugins: { legend: { labels: { color: '#e2e8f0', font: { size: 10 } } } },
                    scales: { y: { grid: { color: '#1e2a3a' }, ticks: { color: '#6b7c93' } }, x: { ticks: { color: '#6b7c93', font: { size: 9 } } } }
                }
            });
            
            socket.on('network_update', function(data) {
                document.getElementById('totalDevices').innerText = data.total;
                document.getElementById('upDevices').innerText = data.up;
                document.getElementById('downDevices').innerText = data.down;
                document.getElementById('health').innerText = data.health + '%';
                document.getElementById('latency').innerText = data.avg_latency;
                document.getElementById('users').innerText = data.user_sessions;
                document.getElementById('lastUpdate').innerText = data.timestamp;
                document.getElementById('alertCount').innerText = data.alerts.length;
                
                if (data.health >= 99) document.getElementById('healthTrend').innerHTML = '✓ Excellent';
                else if (data.health >= 95) document.getElementById('healthTrend').innerHTML = '⚠ Good';
                else document.getElementById('healthTrend').innerHTML = '❌ Critical';
                
                // Update alerts
                if (data.alerts.length === 0) {
                    document.getElementById('alertsList').innerHTML = '<div style="padding: 20px; text-align: center; color: #6b7c93;">No active alerts</div>';
                } else {
                    document.getElementById('alertsList').innerHTML = data.alerts.map(alert => `
                        <div class="alert-item alert-critical">
                            <span class="alert-time">${alert.time}</span>
                            <span class="alert-message">⚠️ ${alert.message}</span>
                        </div>
                    `).join('');
                }
                
                // Update traffic chart
                if (data.traffic && data.traffic.length > 0) {
                    trafficChart.data.labels = data.traffic.map(t => t.timestamp);
                    trafficChart.data.datasets[0].data = data.traffic.map(t => t.inbound);
                    trafficChart.data.datasets[1].data = data.traffic.map(t => t.outbound);
                    trafficChart.update();
                }
            });
            
            socket.on('device_update', function(devices) {
                const coreDiv = document.getElementById('coreDevices');
                const distDiv = document.getElementById('distDevices');
                const serverDiv = document.getElementById('serverDevices');
                const accessDiv = document.getElementById('accessDevices');
                
                coreDiv.innerHTML = '';
                distDiv.innerHTML = '';
                serverDiv.innerHTML = '';
                accessDiv.innerHTML = '';
                
                for (const [name, info] of Object.entries(devices)) {
                    const ledClass = info.status === 'up' ? 'led-up' : 'led-down';
                    const deviceHtml = `
                        <div class="device-node ${info.role}" title="${info.ip} | ${info.location}">
                            <div><span class="device-status-led ${ledClass}"></span><span class="device-name">${name}</span></div>
                            <div class="device-ip">${info.ip}</div>
                            <div class="device-ip" style="font-size: 8px;">${info.latency}ms</div>
                        </div>
                    `;
                    
                    if (info.role === 'core') coreDiv.innerHTML += deviceHtml;
                    else if (info.role === 'distribution') distDiv.innerHTML += deviceHtml;
                    else if (info.role === 'server') serverDiv.innerHTML += deviceHtml;
                    else accessDiv.innerHTML += deviceHtml;
                }
            });
        </script>
    </body>
    </html>
    '''

@socketio.on('connect')
def handle_connect():
    print('NOC Dashboard connected')

if __name__ == '__main__':
    print("="*60)
    print("🏫 RESOURCE ACADEMIA - NOC DASHBOARD")
    print("Enterprise Network Operations Center")
    print("============================================================")
    print("Dashboard: http://localhost:5000")
    print("Engineer: Israr Sadaq | CCNA | CCNP")
    print("============================================================")
    
    monitor_thread = threading.Thread(target=monitor_network, daemon=True)
    monitor_thread.start()
    
    socketio.run(app, host='0.0.0.0', port=5000, debug=False)