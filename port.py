import socket
import threading
from queue import Queue

target = '192.168.10.1'
queue = Queue()

# Results
open_ports = []
closed_ports = []
filtered_ports = []

def portscan(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(1)  # adjust timeout if needed
    try:
        s.connect((target, port))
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

def worker():
    while not queue.empty():
        port = queue.get()
        status = portscan(port)
        if status == "open":
            open_ports.append(port)
        elif status == "closed":
            closed_ports.append(port)
        elif status == "filtered":
            filtered_ports.append(port)
        queue.task_done()

if __name__ == "__main__":
    port_list = range(1, 1025)
    fill_queue(port_list)

    thread_list = []
    for _ in range(50):
        thread = threading.Thread(target=worker)
        thread_list.append(thread)
        thread.start()

    for thread in thread_list:
        thread.join()

    print(f"Target: {target}")
    print("Open ports:", open_ports)
    print("Closed ports:", closed_ports, "...")  # print first 10 only (too many)
    print("Filtered ports:", filtered_ports)
