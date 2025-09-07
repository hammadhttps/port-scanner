import socket
import threading
from queue import Queue
import ipaddress

# Target can be hostname or IP
target = '44.228.249.3'
queue = Queue()

# Results storage
open_ports = []
closed_ports = []
filtered_ports = []

# Ensures thread-safe writes to results
lock = threading.Lock()

# Minimal mapping of well-known ports (for service detection)
COMMON_SERVICES = {
    21: "ftp",
    22: "ssh",
    25: "smtp",
    80: "http",
    443: "https"
}

# Validate IP format
def validate_ip(ip):
    try:
        ipaddress.ip_address(ip)
        return True
    except ValueError:
        return False

# Validate port numbers (must be between 1–65535)
def validate_ports(port_list):
    for port in port_list:
        if not (1 <= port <= 65535):
            raise ValueError(f"Invalid port number: {port}")

# Resolve hostname to IP and try reverse lookup (IP -> hostname)
def resolve_target(target):
    try:
        ip = socket.gethostbyname(target)
    except socket.gaierror:
        print(f"Error: Could not resolve hostname {target}")
        return None, None

    if not validate_ip(ip):
        print(f"Error: Invalid IP address {ip}")
        return None, None

    try:
        hostname = socket.gethostbyaddr(ip)[0]
    except socket.herror:
        hostname = None

    return ip, hostname

# Attempt to connect to port and classify result
def portscan(ip, port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1)  # timeout is key for detecting "filtered"
    try:
        s.connect((ip, port))
        s.close()
        return "open"
    except socket.timeout:
        return "filtered"
    except ConnectionRefusedError:
        return "closed"
    except OSError:
        return "filtered"

# Map port to service name if known
def get_service(port):
    if port in COMMON_SERVICES:
        return COMMON_SERVICES[port]
    try:
        return socket.getservbyport(port)
    except OSError:
        return "unknown"

# Load ports into queue for threads
def fill_queue(port_list):
    for port in port_list:
        queue.put(port)

# Worker function executed by each thread
def worker(ip):
    while not queue.empty():
        port = queue.get()
        status = portscan(ip, port)
        with lock:  # avoid race conditions on shared lists
            if status == "open":
                service = get_service(port)
                open_ports.append((port, service))
            elif status == "closed":
                closed_ports.append(port)
            elif status == "filtered":
                filtered_ports.append(port)
        queue.task_done()

if __name__ == "__main__":
    ip, hostname = resolve_target(target)
    if not ip:
        exit(1)

    # Example: scan first 1024 ports
    port_list = range(1, 1025)
    validate_ports(port_list)
    fill_queue(port_list)

    # Create worker threads
    threads = []
    for _ in range(50):
        thread = threading.Thread(target=worker, args=(ip,))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

    # Final scan summary
    print("\n===== Scan Report =====")
    print(f"Target Input : {target}")
    print(f"Resolved IP  : {ip}")
    if hostname:
        print(f"Reverse DNS  : {hostname}")
    print("\nOpen ports:")
    if open_ports:
        for port, service in sorted(open_ports):
            print(f"  {port:<5} {service}")
    else:
        print("  None")
    print("\nClosed ports  :", closed_ports[:10], "...")
    print("Filtered ports:", filtered_ports if filtered_ports else "None")
