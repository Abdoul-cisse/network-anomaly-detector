# Network Anomaly Detector

A Python-based network anomaly detection system using **Shannon Entropy** to monitor TCP/IP traffic in real-time.

## Features

- **Entropy-based Detection**: Uses Shannon entropy to detect anomalies in network traffic patterns
- **Real-time Monitoring**: Captures and analyzes packets live via Streamlit dashboard
- **Traffic Simulation**: Built-in simulator for DoS attacks and port scanning scenarios
- **Visual Dashboard**: Interactive Streamlit interface with real-time entropy graphs

## Architecture

| Module | Description |
|---|---|
| `detector.py` | Core entropy calculation and anomaly detection engine |
| `simulator.py` | Network traffic simulator (normal, DoS, port scan) |
| `app.py` | Streamlit dashboard for real-time visualization |

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Launch the Dashboard

```bash
streamlit run app.py
```

### Detection Capabilities

- **DoS Attack Detection**: Identifies abnormal concentration of traffic to a single destination
- **Port Scanning Detection**: Detects unusual distribution of destination ports

## Requirements

- Python 3.8+
- Streamlit
- Pandas
- Plotly

## Technical Report

A detailed technical report is available in `rapport_technique.md`.

## License

MIT License
