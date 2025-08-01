# ercs_lmis/ethiopian_red_cross_society_land_management_information_system/api/permission_query.py

import frappe
from frappe.utils import get_time

@frappe.whitelist()
def get_user_default_zone_region_names():
    user = frappe.session.user
    if user == "Administrator" or "System Manager" in frappe.get_roles(user):
        return {"assignment_type": "HQ", "zone": None, "region": None}

    user_assignment = frappe.get_list(
        "User Zone Region Assignment",
        filters={"user": user, "is_active": 1},
        fields=["assignment_type", "zone", "region"],
        limit=1,
        order_by="creation desc"
    )

    if user_assignment:
        assignment = user_assignment[0]
        assignment_type = assignment.assignment_type
        zone_id = assignment.zone
        region_id = assignment.region

        zone_name = None
        region_name = None

        # Fetch the actual zone name
        if zone_id:
            # Assuming 'name' field of Zone DocType holds the human-readable name
            # If your Zone DocType has a specific field like 'zone_title' or 'title' for the name, use that instead of 'name'.
            zone_name = frappe.db.get_value("Zones", zone_id, "zone")
            if not zone_name:
                zone_name = zone_id # Fallback to ID if name not found (shouldn't happen for valid IDs)

        # Fetch the actual region name
        if region_id:
            # Assuming 'name' field of Region DocType holds the human-readable name
            # If your Region DocType has a specific field like 'region_title' or 'title' for the name, use that instead of 'name'.
            region_name = frappe.db.get_value("Regions", region_id, "region")
            if not region_name:
                region_name = region_id # Fallback to ID if name not found

        return {
            "assignment_type": assignment_type,
            "zone": zone_name,     # Now returns the name
            "region": region_name,  # Now returns the name
            "zone_id": zone_id,     # Keep IDs in case they are needed elsewhere
            "region_id": region_id
        }
    else:
        return {"assignment_type": "Unassigned", "zone": None, "region": None}

@frappe.whitelist()
def get_user_default_zone_region():
    """
    Returns the default zone and region for the current user based on
    their User Zone Region Assignment.
    - For Zonal users, returns their assigned zone and its region.
    - For Regional users, returns their assigned region. (Zone will be left blank for selection)
    - For HQ/System Managers, returns None for both.
    """
    user = frappe.session.user

    if "System Manager" in frappe.get_roles(user):
        return {"zone": None, "region": None, "assignment_type": "HQ"}

    assignment = frappe.db.get_value(
        "User Zone Region Assignment",
        {"user": user, "is_active": 1},
        ["region", "zone", "assignment_type"],
        as_dict=True
    )

    if not assignment:
        return {"zone": None, "region": None, "assignment_type": "None"}

    assigned_region = assignment.region
    assigned_zone = assignment.zone
    assignment_type = assignment.assignment_type

    if assignment_type == "HQ":
        return {"zone": None, "region": None, "assignment_type": "HQ"}
    elif assignment_type == "Zonal" and assigned_zone:
        # For zonal user, return their specific zone and its region
        region_of_zone = frappe.db.get_value("Zones", assigned_zone, "region")
        return {"zone": assigned_zone, "region": region_of_zone, "assignment_type": "Zonal"}
    elif assignment_type == "Regional" and assigned_region:
        # For regional user, return their region (they will select a zone later)
        return {"zone": None, "region": assigned_region, "assignment_type": "Regional"}

    return {"zone": None, "region": None, "assignment_type": "None"}
    
def get_user_assigned_locations():
    """
    Helper function to get the user's assigned region and zones from the
    User Zone Region Assignment DocType.
    """
    user = frappe.session.user
    if "System Manager" in frappe.get_roles(user):
        return None, None # System Manager sees everything

    # Try to get the assignment from the new DocType
    assignment = frappe.db.get_value(
        "User Zone Region Assignment",
        {"user": user, "is_active": 1}, # Consider 'is_active' if you added it
        ["region", "zone", "assignment_type"],
        as_dict=True
    )

    if not assignment:
        return None, None # User has no explicit assignment in this DocType (e.g., HQ user or unassigned)

    assigned_region = assignment.region
    assigned_zone = assignment.zone
    assignment_type = assignment.assignment_type # Optional, but can be useful

    if assignment_type == "HQ":
        return None, None # HQ user sees everything

    zones_to_filter_by = []
    if assigned_region:
        # Get all zones for this region
        zones_in_region = frappe.get_list("Zones",
            filters={"region": assigned_region},
            pluck="name"
        )
        zones_to_filter_by.extend(zones_in_region)
    elif assigned_zone:
        # If only zone is assigned (e.g., Zonal User), just return that zone
        zones_to_filter_by.append(assigned_zone)

    return assigned_region, zones_to_filter_by


def properties_permission_query_conditions(user):
    assigned_region, zones_to_filter_by = get_user_assigned_locations()

    # If get_user_assigned_locations returns (None, None), it means HQ or System Manager
    if assigned_region is None and zones_to_filter_by is None:
        return None # No restriction, see everything

    # If the list of zones to filter by is empty, means no relevant assignment found, deny access
    if not zones_to_filter_by:
        return "1=0"

    # Now apply the filter based on the zones collected
    zone_names_escaped = [frappe.db.escape(z) for z in zones_to_filter_by]
    return f"`tabProperties`.`zone` IN ({', '.join(zone_names_escaped)})"


# Repeat for other DocTypes, changing `tabRooms`, `tabTenant`, etc.
def rooms_permission_query_conditions(user):
    assigned_region, zones_to_filter_by = get_user_assigned_locations()
    if assigned_region is None and zones_to_filter_by is None: return None
    if not zones_to_filter_by: return "1=0"
    zone_names_escaped = [frappe.db.escape(z) for z in zones_to_filter_by]
    return f"`tabRooms`.`zone` IN ({', '.join(zone_names_escaped)})"

def tenant_permission_query_conditions(user):
    assigned_region, zones_to_filter_by = get_user_assigned_locations()
    if assigned_region is None and zones_to_filter_by is None: return None
    if not zones_to_filter_by: return "1=0"
    zone_names_escaped = [frappe.db.escape(z) for z in zones_to_filter_by]
    return f"`tabTenants`.`zone` IN ({', '.join(zone_names_escaped)})"

def lease_agreement_permission_query_conditions(user):
    assigned_region, zones_to_filter_by = get_user_assigned_locations()
    if assigned_region is None and zones_to_filter_by is None: return None
    frappe.logger().debug(f"[DEBUG] User: {user}, Assigned Region: {assigned_region}, Zones: {zones_to_filter_by}")
    if not zones_to_filter_by: return "1=0"
    zone_names_escaped = [frappe.db.escape(z) for z in zones_to_filter_by]
    return f"`tabLease Agreement`.`zone` IN ({', '.join(zone_names_escaped)})"

def sales_invoice_permission_query_conditions(user):
    assigned_region, zones_to_filter_by = get_user_assigned_locations()
    if assigned_region is None and zones_to_filter_by is None: return None
    if not zones_to_filter_by: return "1=0"
    zone_names_escaped = [frappe.db.escape(z) for z in zones_to_filter_by]
    return f"`tabInvoice`.`zone` IN ({', '.join(zone_names_escaped)})"

def payment_entry_permission_query_conditions(user):
    assigned_region, zones_to_filter_by = get_user_assigned_locations()
    if assigned_region is None and zones_to_filter_by is None: return None
    if not zones_to_filter_by: return "1=0"
    zone_names_escaped = [frappe.db.escape(z) for z in zones_to_filter_by]
    return f"`tabPayment`.`zone` IN ({', '.join(zone_names_escaped)})"