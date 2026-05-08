import streamlit as st
import paramiko
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime, timedelta
import time
from collections import deque
import json

# Page configuration
st.set_page_config(
    page_title="Linux Server Monitor",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
    <style>
    .metric-card {
        background-color: #f0f2f6;
        padding: 20px;
        border-radius: 10px;
        margin: 10px 0;
    }
    .status-good {
        color: #28a745;
        font-weight: bold;
    }
    .status-warning {
        color: #ffc107;
        font-weight: bold;
    }
    .status-danger {
        color: #dc3545;
        font-weight: bold;
    }
    </style>
""", unsafe_allow_html=True)

# Initialize session state for data storage
if 'cpu_history' not in st.session_state:
    st.session_state.cpu_history = deque(maxlen=60)  # Store last 60 data points (10 min intervals)
if 'memory_history' not in st.session_state:
    st.session_state.memory_history = deque(maxlen=60)
if 'timestamps' not in st.session_state:
    st.session_state.timestamps = deque(maxlen=60)
if 'last_update' not in st.session_state:
    st.session_state.last_update = None

def get_ssh_connection(hostname, username, password, port=22):
    """Establish SSH connection to remote server"""
    try:
        ssh = paramiko.SSHClient()
        ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        ssh.connect(hostname, port=port, username=username, password=password, timeout=10)
        return ssh
    except Exception as e:
        st.error(f"SSH Connection Error: {str(e)}")
        return None

def execute_command(ssh, command):
    """Execute command on remote server"""
    try:
        stdin, stdout, stderr = ssh.exec_command(command)
        output = stdout.read().decode('utf-8').strip()
        error = stderr.read().decode('utf-8').strip()
        return output, error
    except Exception as e:
        return None, str(e)

def parse_top_output(ssh):
    """Parse 'top' command output to extract CPU and Memory usage"""
    try:
        # Get CPU usage from top
        cpu_cmd = "top -bn1 | grep 'Cpu(s)' | awk '{print $2}' | cut -d'%' -f1"
        cpu_output, _ = execute_command(ssh, cpu_cmd)
        
        # Get Memory usage
        mem_cmd = "free | grep Mem | awk '{printf(\"%.2f\", $3/$2 * 100.0)}'"
        mem_output, _ = execute_command(ssh, mem_cmd)
        
        # Get system uptime
        uptime_cmd = "uptime -p"
        uptime_output, _ = execute_command(ssh, uptime_cmd)
        
        # Get number of processes
        proc_cmd = "ps aux | wc -l"
        proc_output, _ = execute_command(ssh, proc_cmd)
        
        # Get load average
        load_cmd = "cat /proc/loadavg | awk '{print $1, $2, $3}'"
        load_output, _ = execute_command(ssh, load_cmd)
        
        if cpu_output and mem_output:
            return {
                'cpu': float(cpu_output),
                'memory': float(mem_output),
                'uptime': uptime_output,
                'processes': int(proc_output) if proc_output else 0,
                'load_avg': load_output,
                'timestamp': datetime.now()
            }
        return None
    except Exception as e:
        st.error(f"Error parsing top output: {str(e)}")
        return None

def get_detailed_stats(ssh):
    """Get detailed system statistics"""
    try:
        stats = {}
        
        # Disk usage
        disk_cmd = "df -h / | tail -1 | awk '{print $5}'"
        disk_output, _ = execute_command(ssh, disk_cmd)
        stats['disk_usage'] = disk_output if disk_output else "N/A"
        
        # Network stats
        net_cmd = "cat /proc/net/dev | grep -E 'eth|wlan' | head -1 | awk '{print $2, $10}'"
        net_output, _ = execute_command(ssh, net_cmd)
        stats['network'] = net_output if net_output else "N/A"
        
        # Top processes by CPU
        top_cpu_cmd = "ps aux --sort=-%cpu | head -6 | tail -5 | awk '{print $11, $3}'"
        top_cpu_output, _ = execute_command(ssh, top_cpu_cmd)
        stats['top_processes'] = top_cpu_output if top_cpu_output else "N/A"
        
        return stats
    except Exception as e:
        return {}

# Sidebar for configuration
st.sidebar.title("🔧 Server Configuration")

hostname = st.sidebar.text_input("Server Hostname/IP", value="192.168.1.100", key="hostname")
username = st.sidebar.text_input("Username", value="root", key="username")
password = st.sidebar.text_input("Password", type="password", key="password")
port = st.sidebar.number_input("SSH Port", value=22, min_value=1, max_value=65535, key="port")

# Refresh interval
refresh_interval = st.sidebar.slider("Refresh Interval (seconds)", min_value=10, max_value=300, value=10, step=10)

# Main title
st.title("📊 Linux Server Status Monitor")
st.markdown("Real-time monitoring of CPU and Memory usage with 10-minute history")

# Connection and data refresh
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("🔄 Refresh Now", use_container_width=True):
        st.session_state.refresh_now = True

with col2:
    if st.button("🗑️ Clear History", use_container_width=True):
        st.session_state.cpu_history.clear()
        st.session_state.memory_history.clear()
        st.session_state.timestamps.clear()
        st.success("History cleared!")

with col3:
    auto_refresh = st.checkbox("Auto Refresh", value=True)

# Main monitoring section
if hostname and username and password:
    ssh = get_ssh_connection(hostname, username, password, port)
    
    if ssh:
        st.success(f"✅ Connected to {hostname}")
        
        # Get current stats
        stats = parse_top_output(ssh)
        
        if stats:
            # Update history
            st.session_state.cpu_history.append(stats['cpu'])
            st.session_state.memory_history.append(stats['memory'])
            st.session_state.timestamps.append(stats['timestamp'])
            st.session_state.last_update = stats['timestamp']
            
            # Display current metrics
            st.markdown("### 📈 Current System Metrics")
            
            metric_col1, metric_col2, metric_col3, metric_col4 = st.columns(4)
            
            with metric_col1:
                cpu_status = "🟢" if stats['cpu'] < 70 else "🟡" if stats['cpu'] < 90 else "🔴"
                st.metric(
                    label="CPU Usage",
                    value=f"{stats['cpu']:.1f}%",
                    delta=None,
                    help="Current CPU utilization"
                )
                st.markdown(f"<p class='status-good'>{cpu_status}</p>", unsafe_allow_html=True)
            
            with metric_col2:
                mem_status = "🟢" if stats['memory'] < 70 else "🟡" if stats['memory'] < 90 else "🔴"
                st.metric(
                    label="Memory Usage",
                    value=f"{stats['memory']:.1f}%",
                    delta=None,
                    help="Current memory utilization"
                )
                st.markdown(f"<p class='status-good'>{mem_status}</p>", unsafe_allow_html=True)
            
            with metric_col3:
                st.metric(
                    label="System Uptime",
                    value=stats['uptime'],
                    help="Time since last reboot"
                )
            
            with metric_col4:
                st.metric(
                    label="Load Average",
                    value=stats['load_avg'],
                    help="1min, 5min, 15min load"
                )
            
            # Charts
            st.markdown("### 📊 Historical Data (Last 10 Minutes)")
            
            if len(st.session_state.cpu_history) > 0:
                chart_col1, chart_col2 = st.columns(2)
                
                with chart_col1:
                    # CPU Chart
                    fig_cpu = go.Figure()
                    fig_cpu.add_trace(go.Scatter(
                        x=list(range(len(st.session_state.cpu_history))),
                        y=list(st.session_state.cpu_history),
                        mode='lines+markers',
                        name='CPU Usage',
                        line=dict(color='#FF6B6B', width=2),
                        fill='tozeroy'
                    ))
                    fig_cpu.update_layout(
                        title="CPU Usage Over Time",
                        xaxis_title="Time Points",
                        yaxis_title="CPU Usage (%)",
                        hovermode='x unified',
                        height=400,
                        template='plotly_white'
                    )
                    fig_cpu.add_hline(y=70, line_dash="dash", line_color="orange", annotation_text="Warning (70%)")
                    fig_cpu.add_hline(y=90, line_dash="dash", line_color="red", annotation_text="Critical (90%)")
                    st.plotly_chart(fig_cpu, use_container_width=True)
                
                with chart_col2:
                    # Memory Chart
                    fig_mem = go.Figure()
                    fig_mem.add_trace(go.Scatter(
                        x=list(range(len(st.session_state.memory_history))),
                        y=list(st.session_state.memory_history),
                        mode='lines+markers',
                        name='Memory Usage',
                        line=dict(color='#4ECDC4', width=2),
                        fill='tozeroy'
                    ))
                    fig_mem.update_layout(
                        title="Memory Usage Over Time",
                        xaxis_title="Time Points",
                        yaxis_title="Memory Usage (%)",
                        hovermode='x unified',
                        height=400,
                        template='plotly_white'
                    )
                    fig_mem.add_hline(y=70, line_dash="dash", line_color="orange", annotation_text="Warning (70%)")
                    fig_mem.add_hline(y=90, line_dash="dash", line_color="red", annotation_text="Critical (90%)")
                    st.plotly_chart(fig_mem, use_container_width=True)
            
            # Detailed Statistics
            st.markdown("### 📋 Detailed System Information")
            
            detailed_stats = get_detailed_stats(ssh)
            
            detail_col1, detail_col2, detail_col3 = st.columns(3)
            
            with detail_col1:
                st.info(f"**Disk Usage:** {detailed_stats.get('disk_usage', 'N/A')}")
            
            with detail_col2:
                st.info(f"**Network I/O:** {detailed_stats.get('network', 'N/A')}")
            
            with detail_col3:
                st.info(f"**Last Updated:** {st.session_state.last_update.strftime('%Y-%m-%d %H:%M:%S') if st.session_state.last_update else 'Never'}")
            
            # Top Processes
            if detailed_stats.get('top_processes'):
                st.markdown("### 🔝 Top Processes by CPU Usage")
                st.code(detailed_stats['top_processes'], language="text")
            
            # Close SSH connection
            ssh.close()
        else:
            st.error("Failed to retrieve system statistics")
    else:
        st.error("Failed to connect to server. Please check your credentials.")
else:
    st.warning("⚠️ Please enter server connection details in the sidebar to begin monitoring.")

# Footer
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p>Linux Server Monitor v1.0 | Powered by Streamlit</p>
    <p style='font-size: 12px; color: gray;'>Auto-refresh every 10 seconds when enabled</p>
</div>
""", unsafe_allow_html=True)

# Auto-refresh logic
if auto_refresh:
    time.sleep(refresh_interval)
    st.rerun()
