import socket
import threading
from queue import Queue

target = 'scanme.nmap.org'   # can be hostname or IP
queue = Queue()

# Results
open_ports = []
closed_ports = []
filtered_ports = []

def resolve_target(target):
    """Convert hostname to IP, and IP to hostname if possible."""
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
    s.settimeout(1)  # adjust timeout if needed
    try:
        s.connect((ip, port))
        s.close()
        return "open"
    except socket.timeout:
        return "filtered"
    except ConnectionRefusedError:
        return "closed"
    except OSError:
        # Other network issues (treat as filtered)
        return "filtered"

def fill_queue(port_list):
    for port in port_list:
        queue.put(port)

def worker(ip):
    while not queue.empty():
        port = queue.get()
        status = portscan(ip, port)
        if status == "open":
            open_ports.append(port)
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

    thread_list = []
    for _ in range(50):
        thread = threading.Thread(target=worker, args=(ip,))
        thread_list.append(thread)
        thread.start()

    for thread in thread_list:
        thread.join()

    print("\n===== Scan Report =====")
    print(f"Target Input : {target}")
    print(f"Resolved IP  : {ip}")
    if hostname:
        print(f"Reverse DNS  : {hostname}")
    print()
    print("Open ports    :", open_ports if open_ports else "None")
    print("Closed ports  :", closed_ports[:10], "...")  # print only first 10
    print("Filtered ports:", filtered_ports if filtered_ports else "None")
