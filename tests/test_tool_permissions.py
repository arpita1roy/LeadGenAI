import pytest

from app.tools import crm_tools


def test_get_lead_details_permission_denied(monkeypatch):

    monkeypatch.setattr(
        crm_tools,
        "check_tool_permission",
        lambda tool_name, permission: False
    )

    with pytest.raises(PermissionError):
        crm_tools.get_lead_details.invoke({"lead_id": 1})


def test_get_hot_leads_permission_denied(monkeypatch):

    monkeypatch.setattr(
        crm_tools,
        "check_tool_permission",
        lambda tool_name, permission: False
    )

    with pytest.raises(PermissionError):
        crm_tools.get_hot_leads.invoke({})