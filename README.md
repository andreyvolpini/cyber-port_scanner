# Multithreaded TCP Port Scanner
A simple and educational **multithreaded TCP port scanner** written in Python.  
This project was built with the goal of **understanding how port scanners work internally**, including sockets, TCP connections, banner grabbing, timeouts, and concurrency.

It uses a **TCP Connect Scan** approach (similar to `nmap -sT`) and is designed to be clear, readable, and extensible.

<br>

## How It Works

1. Resolves the target hostname to an IP address
2. Parses the port range
3. Creates a thread pool
4. Each thread:
   - Attempts a TCP connection to a port
   - If open, optionally grabs the service banner
5. Results are collected and displayed

This scanner cannot distinguish between `closed` and `filtered` ports

---
<br>

## Requirements

- Python **3.8+**
- Linux / macOS / WSL

No external dependencies required.

---
<br>


## Usage

For help:
```bash
./port_scanner.py -h
```

Basic scan:
```bash
./port_scanner.py 127.0.0.1
```

Custom port range:
```bash
./port_scanner.py 192.168.1.1 -p 1-65535
```

Increase threads:
```bash
./port_scanner.py scanme.nmap.org -T 50
```

Disable banner grabbing:
```bash
./port_scanner.py scanme.nmap.org --no-banner
```

Custom timeout:
```bash
./port_scanner.py scanme.nmap.org --timeout 1.0
```

---
<br>
<br>

## Output Example:

```text
    ____             __     _____                                 
   / __ \____  _____/ /_   / ___/_________ _____  ____  ___  _____
  / /_/ / __ \/ ___/ __/   \__ \/ ___/ __ `/ __ \/ __ \/ _ \/ ___/
 / ____/ /_/ / /  / /_    ___/ / /__/ /_/ / / / / / / /  __/ /    
/_/    \____/_/   \__/   /____/\___/\__,_/_/ /_/_/ /_/\___/_/  

[*] Scanning scanme.nmap.org ports 1-1024
[*] Threads: 20
[*] Timeout: 2.00s

PORT     STATE  SERVICE
22       OPEN   SSH-2.0-OpenSSH_7.6p1
80       OPEN   HTTP/1.1 200 OK

[+] Found 2 open port(s)
[*] Scan completed in 3.42 seconds
```

---
<br>
<br>
<br>

## Limitations

- TCP Connect scan only
- No UDP scanning
- No SYN scan (requires raw sockets and root)
- Banner grabbing may fail for some services

---
<br>

## Educational Notes

- `AF_INET` → IPv4 addressing
- `SOCK_STREAM` → TCP transport
- Uses OS-level `connect()` calls
- Threads are used for I/O-bound concurrency
- Suitable for learning **how scanners work internally**

---
<br>

## Legal Disclaimer

This tool is intended for **educational purposes only**.

Only scan:
- Systems you own
- Systems you have **explicit permission** to test

Unauthorized scanning may be illegal.

---
<br>

#### `Created` by ***Andrey Volpini***
