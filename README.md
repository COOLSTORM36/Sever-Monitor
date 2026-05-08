# Linux Server Status Monitor 📊

A real-time web-based dashboard for monitoring Linux server performance using Python and Streamlit. Monitor CPU and memory usage with automatic 10-minute historical data tracking.

## Features ✨

- **Real-time Monitoring**: Live CPU and memory usage tracking
- **Historical Charts**: Visual graphs showing CPU and memory trends over the last 10 minutes
- **System Metrics**: Display uptime, load average, and process count
- **Detailed Statistics**: Disk usage, network I/O, and top processes by CPU
- **Auto-refresh**: Configurable automatic refresh intervals (10-300 seconds)
- **Status Indicators**: Color-coded status (🟢 Good, 🟡 Warning, 🔴 Critical)
- **Remote SSH Connection**: Monitor any Linux server via SSH

## Requirements 📋

- Python 3.8 or higher
- SSH access to the Linux server you want to monitor
- Internet connection (for Streamlit cloud features, optional)

## Installation 🚀

### Step 1: Install Python Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install streamlit==1.28.1 paramiko==3.3.1 pandas==2.1.1 plotly==5.17.0
```

### Step 2: Prepare Your Linux Server

Ensure your Linux server has the following commands available (most Linux distributions have these by default):
- `top` - for CPU usage
- `free` - for memory usage
- `uptime` - for system uptime
- `ps` - for process information
- `df` - for disk usage
- `/proc/loadavg` - for load average

## Usage 🎯

### Running the Dashboard

```bash
streamlit run server_monitor.py
```

The application will start and open in your default web browser at `http://localhost:8501`

### Configuration

1. **Server Connection Details** (in the left sidebar):
   - **Server Hostname/IP**: Enter the IP address or hostname of your Linux server
   - **Username**: SSH username (e.g., `root`, `ubuntu`, `admin`)
   - **Password**: SSH password for authentication
   - **SSH Port**: Default is 22 (change if your server uses a different port)

2. **Monitoring Settings**:
   - **Refresh Interval**: Choose how often to update data (10-300 seconds)
   - **Auto Refresh**: Toggle automatic refresh on/off
   - **Refresh Now**: Manually trigger an immediate update
   - **Clear History**: Reset all historical data

### Dashboard Sections

#### 📈 Current System Metrics
- **CPU Usage**: Current CPU utilization percentage with status indicator
- **Memory Usage**: Current memory utilization percentage with status indicator
- **System Uptime**: Time since the last system reboot
- **Load Average**: 1-minute, 5-minute, and 15-minute load averages

#### 📊 Historical Data Charts
- **CPU Usage Chart**: Line graph showing CPU trends over time with warning (70%) and critical (90%) thresholds
- **Memory Usage Chart**: Line graph showing memory trends over time with warning (70%) and critical (90%) thresholds

#### 📋 Detailed System Information
- **Disk Usage**: Root partition usage percentage
- **Network I/O**: Network interface statistics
- **Last Updated**: Timestamp of the last data refresh

#### 🔝 Top Processes by CPU Usage
- Lists the top 5 processes consuming the most CPU resources

## Status Indicators 🎨

- 🟢 **Green**: Normal operation (< 70%)
- 🟡 **Yellow**: Warning level (70-90%)
- 🔴 **Red**: Critical level (> 90%)

## Example Workflow 📝

1. Start the application: `streamlit run server_monitor.py`
2. Enter your server details in the sidebar:
   - Hostname: `192.168.1.100`
   - Username: `ubuntu`
   - Password: `your_password`
   - Port: `22`
3. Set refresh interval to 10 seconds
4. Enable auto-refresh
5. Watch the dashboard update in real-time!

## Troubleshooting 🔧

### Connection Issues
- **"SSH Connection Error"**: Check hostname, username, password, and port
- **"Connection refused"**: Ensure SSH service is running on the target server
- **"Authentication failed"**: Verify username and password are correct

### Data Retrieval Issues
- **"Failed to retrieve system statistics"**: Some Linux commands may not be available
- **"N/A" values**: The server may not have the required system files or commands

### Performance Issues
- If the dashboard is slow, increase the refresh interval
- Reduce the number of concurrent connections to the server

## Security Notes 🔒

⚠️ **Important**: 
- This application stores SSH credentials in memory during the session
- Do not use this on untrusted networks
- Consider using SSH key-based authentication instead of passwords
- For production use, implement proper credential management

## Advanced Configuration 🛠️

### Modifying Thresholds

Edit the status indicator thresholds in `server_monitor.py`:

```python
cpu_status = "🟢" if stats['cpu'] < 70 else "🟡" if stats['cpu'] < 90 else "🔴"
```

Change `70` and `90` to your desired thresholds.

### Adding More Metrics

You can extend the `get_detailed_stats()` function to collect additional metrics:

```python
def get_detailed_stats(ssh):
    # Add your custom commands here
    custom_cmd = "your_command_here"
    custom_output, _ = execute_command(ssh, custom_cmd)
    stats['custom_metric'] = custom_output
    return stats
```

## File Structure 📁

```
.
├── server_monitor.py      # Main Streamlit application
├── requirements.txt       # Python dependencies
└── README.md             # This file
```

## License 📄

This project is provided as-is for monitoring purposes.

## Support 💬

For issues or questions:
1. Check the troubleshooting section above
2. Verify your Linux server has all required commands
3. Ensure SSH connectivity with: `ssh username@hostname`

## Version History 📚

### v1.0 (Current)
- Initial release
- Real-time CPU and memory monitoring
- 10-minute historical data tracking
- Remote SSH connection support
- Auto-refresh functionality
- Detailed system statistics

---

**Happy Monitoring!** 🚀
