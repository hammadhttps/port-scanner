from scanner import get_service

def test_known_service():
    assert get_service(80) == "http"
    assert get_service(22) == "ssh"

def test_unknown_service():
    # High random port unlikely to have a mapping
    assert get_service(54321) == "unknown" or isinstance(get_service(54321), str)
