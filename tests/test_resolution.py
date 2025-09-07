import socket
import pytest
from scanner import resolve_target, validate_ip

def test_resolve_valid_hostname():
    ip, hostname = resolve_target("scanme.nmap.org")
    assert ip is not None
    assert validate_ip(ip)

def test_resolve_invalid_hostname():
    ip, hostname = resolve_target("nonexistent.host.example")
    assert ip is None
    assert hostname is None

def test_resolve_reverse_dns():
    ip, hostname = resolve_target("scanme.nmap.org")
    # hostname may or may not resolve, but should not crash
    assert ip is not None
