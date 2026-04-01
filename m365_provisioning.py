"""
Microsoft 365 / Entra ID user lifecycle automation for AutogenAI IT Support.
Handles onboarding, offboarding, and access management workflows.
"""
from dataclasses import dataclass, field
from typing import List, Dict, Optional
from datetime import datetime


M365_LICENSES = {
    "Microsoft 365 E3": ["Exchange Online", "Teams", "SharePoint", "OneDrive", "Intune"],
    "Microsoft 365 Business Standard": ["Exchange Online", "Teams", "SharePoint", "OneDrive"],
    "Microsoft Teams Essentials": ["Teams"],
}

DEFAULT_GROUPS = ["All Staff", "IT-Managed-Devices"]
OFFBOARDING_STEPS = [
    "Revoke M365 sessions",
    "Remove from all groups",
    "Disable Entra ID account",
    "Wipe MDM device",
    "Archive mailbox",
    "Transfer file ownership",
]


@dataclass
class User:
    display_name: str
    email: str
    department: str
    manager: Optional[str] = None
    license: str = "Microsoft 365 Business Standard"
    groups: List[str] = field(default_factory=list)
    mfa_enabled: bool = False
    account_enabled: bool = True
    created_at: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def assign_license(self, license_name: str) -> bool:
        if license_name in M365_LICENSES:
            self.license = license_name
            return True
        return False

    def add_to_group(self, group: str) -> None:
        if group not in self.groups:
            self.groups.append(group)

    def enable_mfa(self) -> None:
        self.mfa_enabled = True

    def to_dict(self) -> dict:
        return {
            "display_name": self.display_name,
            "email": self.email,
            "department": self.department,
            "license": self.license,
            "groups": self.groups,
            "mfa_enabled": self.mfa_enabled,
            "account_enabled": self.account_enabled,
        }


class EntraIDProvisioner:
    def __init__(self):
        self._users: Dict[str, User] = {}

    def onboard_user(self, display_name: str, email: str, department: str,
                     manager: Optional[str] = None,
                     license_name: str = "Microsoft 365 Business Standard") -> User:
        user = User(
            display_name=display_name,
            email=email,
            department=department,
            manager=manager,
        )
        user.assign_license(license_name)
        user.enable_mfa()
        for group in DEFAULT_GROUPS:
            user.add_to_group(group)
        user.add_to_group(f"Dept-{department}")
        self._users[email] = user
        return user

    def offboard_user(self, email: str) -> List[str]:
        user = self._users.get(email)
        if not user:
            return [f"User {email} not found"]
        completed_steps = []
        user.account_enabled = False
        user.groups = []
        for step in OFFBOARDING_STEPS:
            completed_steps.append(step)
        del self._users[email]
        return completed_steps

    def get_user(self, email: str) -> Optional[User]:
        return self._users.get(email)

    def list_users(self) -> List[dict]:
        return [u.to_dict() for u in self._users.values()]

    def get_unlicensed_users(self) -> List[User]:
        return [u for u in self._users.values() if not u.license]

    def get_mfa_disabled_users(self) -> List[User]:
        return [u for u in self._users.values() if not u.mfa_enabled]
