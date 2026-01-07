#!/usr/bin/env python3

import sys
import time
import socket
import argparse
from concurrent.futures import ThreadPoolExecutor, as_completed


def banner():
	print(r"""
    ____             __     _____                                 
   / __ \____  _____/ /_   / ___/_________ _____  ____  ___  _____
  / /_/ / __ \/ ___/ __/   \__ \/ ___/ __ `/ __ \/ __ \/ _ \/ ___/
 / ____/ /_/ / /  / /_    ___/ / /__/ /_/ / / / / / / /  __/ /    
/_/    \____/_/   \__/   /____/\___/\__,_/_/ /_/_/ /_/\___/_/   
""")
# Font: Slant

def is_valid_port(port):
	return 0 <= port <= 65535


def valid_target(target):
	try:
		socket.gethostbyname(target)
		return target
	except:
		print(f"[-] Error: Could not resolve hostname '{target}'")
		return None
	

def parse_ports(port_range):
	try:
		start, end = map(int, port_range.split("-"))
		if not (is_valid_port(start) and is_valid_port(end)):
			raise ValueError
		return start, end
	except ValueError:
		print("[-] Error: Invalid port range. Use start-end (e.g. 1-1024)")
		sys.exit(1)


def connect_socket(target, port, timeout):
	sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
	sock.settimeout(timeout)
	try:
		sock.connect((target, port))
		return sock
	except Exception:
		sock.close()
		return None
	

def grab_banner(sock, timeout):
	try:
		sock.settimeout(timeout)
		data = sock.recv(1024)
		if data:
			return data.decode(errors="ignore)").strip()
	except Exception:
		pass

	try:
		sock.sendall(b"\r\n")
		sock.settimeout(timeout)
		data =  sock.recv(1024)
		if data:
			return data.decode(errrors="ignore").strip()
	except Exception:
		pass

	return None


def scan_port(target, port, banner_enabled, timeout):
	sock = connect_socket(target, port, timeout)
	if not sock:
		return None
	
	banner = grab_banner(sock, timeout)
	if not banner_enabled:
		return None
	
	try:
		sock.close()
	except Exception:
		pass

	return (port, banner)


def scan_range(target, start_port, end_port, threads, banner_enabled, timeout):
	print(f"\n[*] Scanning {target} ports {start_port}-{end_port}")
	print(f"[*] Threads: {threads}")
	print(f"[*] Timeout: {timeout:.2f}s\n")
	print(f"{'PORT':<8} {'STATE':<6} SERVICE")

	ports_scan = range(start_port, end_port + 1)
	start_time = time.time()
	open_ports = []
	total_ports = len(ports_scan)

	with ThreadPoolExecutor(max_workers=threads) as executor:
		future_ports = {
			executor.submit(scan_port, target, port, banner_enabled, timeout): port
			for port in ports_scan
		}

		count = 0
		for future in as_completed(future_ports):
			count += 1
			sys.stdout.write(f"\r[*] Progress: {count}/{total_ports}")
			sys.stdout.flush()

			result = future.result()
			if result:
				open_ports.append(result)

	print("\r" + " " * 40 + "\r", end="")

	for port, banner in sorted(open_ports):
		print(f"{port:<8} OPEN   {banner or ''}")

	total_time = time.time() - start_time
	print(f"\n[+] Found {len(open_ports)} open port(s)")
	print(f"[*] Scan completed in {total_time:.2f} seconds")


def parse_arguments():
	parser = argparse.ArgumentParser(description="Multithreaded TCP Port Scanner")

	parser.add_argument("target", help="Target host or IP")
	parser.add_argument("-p", "--ports", default="1-1024", help="Port range")
	parser.add_argument("-T", "--threads", type=int, default=20, help="Number of threads")
	parser.add_argument("--timeout", type=float, default=2.0, help="Socket timeout")
	parser.add_argument("--no-banner", action="store_true", help="Disable banner grabbing")

	return parser.parse_args()


def main():
	args = parse_arguments()

	if 0 > args.threads > 100:
		print("[-] Error: Threads must be > 0 and <= 100")
		sys.exit(1)

	if args.timeout <= 0:
		print("[-] Error: timeout must be > 0")
		sys.exit(1)

	if not args.no_banner:
		banner()

	ip = valid_target(args.target)
	if not ip:
		sys.exit(1)

	start, end = parse_ports(args.ports)

	try:
		scan_range(
			ip,
			start,
			end,
			args.threads,
			not args.no_banner,
			args.timeout
		)
	except KeyboardInterrupt:
		print("\n[-] Scan cancelled")
		sys.exit(0)

if __name__ == "__main__":
	main()

