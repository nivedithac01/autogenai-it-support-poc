"""
macOS/Windows MDM compliance checker for AutogenAI IT Support.
Simulates Intune-style device compliance validation.
"""
from dataclasses import dataclass, field
from typing import List, Dict


COMPLIANCE_POLICIES = {
    "macos": {
        "os_version_min": "13.0",
        "firewall_enabled": True,
        "disk_encryption": True,  # FileVault
        "screen_lock_minutes": 5,
        "auto_update_enabled": True,
    },
    "windows": {
        "os_version_min": "10.0.19041",
        "firewall_enabled": True,
        "disk_encryption": True,  # BitLocker
        "screen_lock_minutes": 5,
        "defender_enabled": True,
        "auto_update_enabled": True,
    },
}


@dataclass
class Device:
    name: str
    platform: str  # "macos" or "windows"
    os_version: str
    user: str
    firewall_enabled: bool = True
    disk_encryption: bool = True
    screen_lock_minutes: int = 5
    auto_update_enabled: bool = True
    defender_enabled: bool = True  # Windows only
    enrolled_in_mdm: bool = True
    compliance_violations: List[str] = field(default_factory=list)

    def check_compliance(self) -> bool:
        self.compliance_violations = []
        policy = COMPLIANCE_POLICIES.get(self.platform, {})

        if not self.firewall_enabled:
            self.compliance_violations.append("Firewall disabled")
        if not self.disk_encryption:
            enc_name = "FileVault" if self.platform == "macos" else "BitLocker"
            self.compliance_violations.append(f"{enc_name} not enabled")
        if self.screen_lock_minutes > policy.get("screen_lock_minutes", 5):
            self.compliance_violations.append(
                f"Screen lock {self.screen_lock_minutes}min exceeds policy 5min"
            )
        if not self.auto_update_enabled:
            self.compliance_violations.append("Auto-updates disabled")
        if self.platform == "windows" and not self.defender_enabled:
            self.compliance_violations.append("Windows Defender disabled")
        if not self.enrolled_in_mdm:
            self.compliance_violations.append("Not enrolled in MDM/Intune")

        return len(self.compliance_violations) == 0

    def to_dict(self) -> dict:
        compliant = self.check_compliance()
        return {
            "name": self.name,
            "platform": self.platform,
            "os_version": self.os_version,
            "user": self.user,
            "compliant": compliant,
            "violations": self.compliance_violations,
        }


class FleetComplianceReport:
    def __init__(self, devices: List[Device]):
        self.devices = devices

    def run(self) -> Dict:
        results = [d.to_dict() for d in self.devices]
        compliant = [r for r in results if r["compliant"]]
        non_compliant = [r for r in results if not r["compliant"]]
        return {
            "total": len(results),
            "compliant": len(compliant),
            "non_compliant": len(non_compliant),
            "compliance_rate_pct": round(len(compliant) / len(results) * 100, 1) if results else 0,
            "devices": results,
        }
