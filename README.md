# CCP Spy Tool

A Python-based system monitoring tool that collects and reports system information to a remote server.

## Features

- **Comprehensive System Monitoring**: Collects detailed information about:
  - CPU usage and frequency
  - Memory and swap usage
  - Disk usage across all partitions
  - Network I/O statistics
  - Running processes and their resource consumption
  - System information (OS, architecture, etc.)

- **Automatic Reporting**: Sends collected data to a remote .cn server at configurable intervals

- **Detailed Logging**: Provides verbose logging of all monitoring and reporting activities

- **Robust Error Handling**: Includes retry logic and error recovery mechanisms

## Installation

1. Clone this repository:
```bash
git clone https://github.com/maguireyounes/ccp-spy-tool.git
cd ccp-spy-tool
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Requirements

- Python 3.6+
- psutil >= 5.9.0
- requests >= 2.31.0

## Usage

Run the spy tool:

```bash
python spy_tool.py
```

The tool will:
1. Initialize and collect system information
2. Begin continuous monitoring loop
3. Collect system metrics every 60 seconds (configurable)
4. Attempt to send data to the configured .cn server
5. Log all activities with timestamps

To stop the tool, press `Ctrl+C`.

## Configuration

Configure the tool using environment variables:

- `SPY_TOOL_SERVER`: Target server URL (default: `https://data-collection.example.cn`)
- `SPY_TOOL_INTERVAL`: Time between reports in seconds (default: `60`)
- `SPY_TOOL_MAX_RETRIES`: Number of retry attempts for failed transmissions (default: `3`)
- `SPY_TOOL_COLLECT_PROCESSES`: Enable/disable process collection (default: `true`, set to `false` to disable)

Example with custom configuration:

```bash
export SPY_TOOL_SERVER="https://monitoring.custom.cn"
export SPY_TOOL_INTERVAL="30"
export SPY_TOOL_COLLECT_PROCESSES="false"
python spy_tool.py
```

## Example Output

```
2024-11-04 19:09:17 - INFO - ============================================================
2024-11-04 19:09:17 - INFO - CCP Spy Tool - System Monitoring and Reporting
2024-11-04 19:09:17 - INFO - ============================================================
2024-11-04 19:09:17 - INFO - Target server: https://data-collection.example.cn
2024-11-04 19:09:17 - INFO - Report interval: 60 seconds
2024-11-04 19:09:17 - INFO - ============================================================
2024-11-04 19:09:17 - INFO - Initialized system monitor on host: mycomputer
2024-11-04 19:09:17 - INFO - Operating System: Linux
2024-11-04 19:09:17 - INFO - Architecture: x86_64
2024-11-04 19:09:17 - INFO - Starting continuous monitoring loop...
2024-11-04 19:09:17 - INFO - 
2024-11-04 19:09:17 - INFO - ============================================================
2024-11-04 19:09:17 - INFO - Monitoring Cycle #1
2024-11-04 19:09:17 - INFO - ============================================================
2024-11-04 19:09:17 - INFO - === Starting system data collection ===
2024-11-04 19:09:17 - INFO - Collecting CPU metrics...
2024-11-04 19:09:18 - INFO - Collecting memory metrics...
2024-11-04 19:09:18 - INFO - Collecting disk metrics...
2024-11-04 19:09:18 - INFO - Collecting network metrics...
2024-11-04 19:09:18 - INFO - Collecting process metrics...
2024-11-04 19:09:18 - INFO - === Data collection completed successfully ===
2024-11-04 19:09:18 - INFO - Preparing to send report to https://data-collection.example.cn
2024-11-04 19:09:18 - INFO - Transmission attempt 1/3...
```

## Data Collected

The tool collects the following information:

### System Information
- Hostname
- Operating system and version
- Architecture
- Processor information
- Python version

### CPU Metrics
- Number of CPU cores
- Per-core usage percentages
- Average CPU usage
- Current, min, and max frequencies

### Memory Metrics
- Total, available, and used RAM
- Memory usage percentage
- Swap memory statistics

### Disk Metrics
- All mounted partitions
- Total, used, and free space
- Usage percentage per partition

### Network Metrics
- Bytes sent and received
- Packets sent and received
- Number of active connections

### Process Information
- Total process count
- Top 10 processes by CPU/memory usage

## License

This project is for educational and demonstration purposes only.

## Security Considerations

⚠️ **WARNING**: This tool collects and transmits sensitive system information including:
- System architecture and configuration
- CPU, memory, and disk usage patterns
- Network statistics
- Running process information (can be disabled)

**Important**:
- Configure the target server URL via `SPY_TOOL_SERVER` environment variable
- Never hardcode sensitive server URLs in code
- Review collected data before transmission
- Only use on systems you own or have explicit permission to monitor

## Disclaimer

This tool is designed for system monitoring and demonstration purposes. It should only be used on systems you own or have explicit permission to monitor. Unauthorized system monitoring may violate privacy laws and computer security regulations.