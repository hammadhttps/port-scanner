import socket
import threading
from queue import Queue


target='192.168.10.1'
queue=Queue()
open_ports=[]

def portscan(port):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.settimeout(0.5)
    try:
        s.connect(('192.168.10.1', port))
        s.close()
        return True
    except:
        return False

def fill_queue(port_list):
    for port in port_list:
        queue.put(port)

    
if __name__ == "__main__":
    for port in range(1, 1025):
        if portscan(port):
            print(f"Port {port} is open")