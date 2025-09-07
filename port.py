import socket
import threading
from queue import Queue

target = 'scanme.nmap.org'
queue = Queue()

open_ports = []
closed_ports = []
filtered_ports = []

def resolve_target(target):
    try:
        ip = socket.gethostbyname(target)
    except socket.gaierror:
        print(f"Error: Could not resolve hostname {target}")
        return None, None

    try:
        hostname = socket.gethostbyaddr(ip)[0]
    except socket.herror:
        hostname = None

    return ip, hostname

def portscan(ip, port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1)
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

def get_service(port):
    try:
        return socket.getservbyport(port)
    except OSError:
        return "unknown"

def fill_queue(port_list):
    for port in port_list:
        queue.put(port)

def worker(ip):
    while not queue.empty():
        port = queue.get()
        status = portscan(ip, port)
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

    port_list = range(1, 1025)
    fill_queue(port_list)

    threads = []
    for _ in range(50):
        thread = threading.Thread(target=worker, args=(ip,))
        threads.append(thread)
        thread.start()

    for thread in threads:
        thread.join()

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
