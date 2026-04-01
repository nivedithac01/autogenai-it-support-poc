import pytest
from m365_provisioning import EntraIDProvisioner, User, OFFBOARDING_STEPS


def test_onboard_user():
    p = EntraIDProvisioner()
    user = p.onboard_user("Alice Smith", "alice@autogenai.com", "Engineering")
    assert user.mfa_enabled is True
    assert "All Staff" in user.groups
    assert "Dept-Engineering" in user.groups
    assert user.license == "Microsoft 365 Business Standard"


def test_onboard_with_custom_license():
    p = EntraIDProvisioner()
    user = p.onboard_user("Bob Jones", "bob@autogenai.com", "IT",
                          license_name="Microsoft 365 E3")
    assert user.license == "Microsoft 365 E3"


def test_offboard_user():
    p = EntraIDProvisioner()
    p.onboard_user("Carol Lee", "carol@autogenai.com", "Marketing")
    steps = p.offboard_user("carol@autogenai.com")
    assert len(steps) == len(OFFBOARDING_STEPS)
    assert p.get_user("carol@autogenai.com") is None


def test_offboard_nonexistent_user():
    p = EntraIDProvisioner()
    result = p.offboard_user("ghost@autogenai.com")
    assert "not found" in result[0]


def test_list_users():
    p = EntraIDProvisioner()
    p.onboard_user("A", "a@autogenai.com", "Dept1")
    p.onboard_user("B", "b@autogenai.com", "Dept2")
    users = p.list_users()
    assert len(users) == 2
