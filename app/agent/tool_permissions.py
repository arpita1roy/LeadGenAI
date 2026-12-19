
from enum import Enum


# Available permission levels
class PermissionLevel(str, Enum):
    READ = "read"
    WRITE = "write"


# CRM statuses currently supported by the project
ALLOWED_CRM_STATUSES = frozenset({
    "New",
    "Contacted"
})


# Central registry of CRM tool permissions
TOOL_PERMISSIONS = {
    "get_lead_details": PermissionLevel.READ,
    "get_hot_leads": PermissionLevel.READ,
}


# Operations that require human approval
APPROVAL_REQUIRED_ACTIONS = frozenset({
    "update_status",
    "delete_lead",
    "send_email",
    "schedule_followup"
})


def check_tool_permission(
    tool_name: str,
    required_permission: PermissionLevel
) -> bool:
    """Check whether a CRM tool has the required permission."""

    granted_permission = TOOL_PERMISSIONS.get(tool_name)

    if granted_permission is None:
        return False

    return granted_permission == required_permission


def validate_crm_status(proposed_status: str) -> bool:
    """Check whether a proposed CRM status is allowed."""

    return proposed_status in ALLOWED_CRM_STATUSES


def requires_human_approval(action: str) -> bool:
    """Check whether an action requires human approval."""

    return action in APPROVAL_REQUIRED_ACTIONS
