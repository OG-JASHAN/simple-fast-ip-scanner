# Simple and Fast IP Scanner

A high-performance, visually polished port scanner designed for Termux, built with Python and the Rich library.

## Features
- 🚀 **Multithreaded**: Fast scanning using `ThreadPoolExecutor`.
- 💎 **Beautiful UI**: Rich-powered console interface with progress bars and tables.
- 🔍 **Service Discovery**: Attempts to identify services running on open ports.
- 🚩 **Banner Grabbing**: Retrieves service banners where available.
- 📱 **Termux Optimized**: Lightweight and designed for mobile terminal environments.

## Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/YOUR_USERNAME/simple-fast-ip-scanner.git
   cd simple-fast-ip-scanner
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

Run the scanner:
```bash
python port_scanner.py
```

Follow the prompts to enter the target IP/hostname and the port range.

## Requirements
- Python 3.x
- `rich` library

## License
MIT
