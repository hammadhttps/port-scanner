import pytest
from scanner import validate_ip, validate_ports

def test_valid_ip():
    assert validate_ip("192.168.1.1")
    assert validate_ip("8.8.8.8")

def test_invalid_ip():
    assert not validate_ip("999.999.999.999")
    assert not validate_ip("abc.def.ghi.jkl")

def test_valid_ports():
    validate_ports([22, 80, 443])  # should not raise

def test_invalid_ports():
    with pytest.raises(ValueError):
        validate_ports([0, 70000])  # out of valid range
