import pytest
from device_compliance import Device, FleetComplianceReport


def test_compliant_macos_device():
    d = Device(name="MBP-001", platform="macos", os_version="14.2", user="alice@autogenai.com")
    assert d.check_compliance() is True
    assert d.compliance_violations == []


def test_non_compliant_firewall_disabled():
    d = Device(name="WIN-001", platform="windows", os_version="10.0.22000",
               user="bob@autogenai.com", firewall_enabled=False)
    assert d.check_compliance() is False
    assert any("Firewall" in v for v in d.compliance_violations)


def test_non_compliant_no_encryption():
    d = Device(name="MBP-002", platform="macos", os_version="13.6", user="carol@autogenai.com",
               disk_encryption=False)
    assert d.check_compliance() is False
    assert any("FileVault" in v for v in d.compliance_violations)


def test_fleet_report():
    devices = [
        Device("MBP-001", "macos", "14.2", "alice@autogenai.com"),
        Device("WIN-001", "windows", "10.0.22000", "bob@autogenai.com", firewall_enabled=False),
    ]
    report = FleetComplianceReport(devices).run()
    assert report["total"] == 2
    assert report["compliant"] == 1
    assert report["non_compliant"] == 1
    assert report["compliance_rate_pct"] == 50.0


def test_not_enrolled_in_mdm():
    d = Device(name="BYOD-001", platform="macos", os_version="13.0", user="dave@autogenai.com",
               enrolled_in_mdm=False)
    assert d.check_compliance() is False
    assert any("MDM" in v for v in d.compliance_violations)
