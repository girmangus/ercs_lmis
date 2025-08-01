# apps/ercs_lmis/ercs_lmis/ethiopian_red_cross_society_land_management_information_system/api/dashboard.py
import frappe
from ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.permission_query import get_user_default_zone_region

@frappe.whitelist()
def get_region_property_summary(region=None, zone=None, building_type=None, leased_status=None):
    user_context = get_user_default_zone_region()
    assignment_type = user_context.get("assignment_type")

    result = []

    # For HQ users, allow filtering or show all
    if assignment_type == "HQ":
        region_name = region or None
        zone_name = zone or None

    # For Regional users, enforce assigned region
    elif assignment_type == "Regional":
        region_name = user_context["region"]
        zone_name = zone or None

    # For Zonal users, enforce assigned region and zone
    elif assignment_type == "Zonal":
        region_name = user_context["region"]
        zone_name = user_context["zone"]

    else:
        frappe.throw("You are not assigned to any region or zone.")

    # Construct dynamic filters
    filters = {}
    if region_name:
        filters["region"] = region_name
    if zone_name:
        filters["zone"] = zone_name
    if building_type:
        filters["building_type"] = building_type

    # Get properties under current filters
    properties = frappe.get_all("Properties", filters=filters, fields=["name", "total_rooms"])
    property_names = [p.name for p in properties]
    total_properties = len(properties)
    total_rooms = sum([p.total_rooms or 0 for p in properties])


    # Leased rooms query
    leased_rooms = 0
    available_rooms = 0


    if property_names:
        placeholders = ", ".join(["%s"] * len(property_names))

        # Count leased rooms
        leased_query = f"""
            SELECT COUNT(*) FROM `tabRooms` r
            WHERE r.property IN ({placeholders}) AND r.status = 'Leased'
        """
        leased_rooms = frappe.db.sql(leased_query, tuple(property_names))[0][0]

        # Count available rooms
        available_query = f"""
            SELECT COUNT(*) FROM `tabRooms` r
            WHERE r.property IN ({placeholders}) AND r.status = 'Available'
        """
        available_rooms = frappe.db.sql(available_query, tuple(property_names))[0][0]

    # Label region/zone for display
    display_region = region_name or "All Regions"
    display_zone = zone_name or "All Zones"

    result.append({
        "region": display_region,
        "zone": display_zone,
        "total_properties": total_properties,
        "total_rooms": total_rooms,
        "leased_rooms": leased_rooms,
        "available_rooms": available_rooms
    })

    return result


@frappe.whitelist()
def get_building_types():
    types = frappe.db.sql("""
        SELECT DISTINCT building_type FROM `tabProperties`
        WHERE building_type IS NOT NULL AND building_type != ''
    """, as_list=True)

    # Return list of strings, e.g. [["Residential"], ["Commercial"]] -> flatten
    return [t[0] for t in types]


@frappe.whitelist()
def get_region_summary():
    regions = frappe.get_all("Regions", fields=["name", "region"])
    result = []

    for r in regions:
        properties = frappe.get_all("Properties", filters={"region": r.name}, fields=["name", "total_rooms"])
        total_properties = len(properties)
        total_rooms = sum([p.total_rooms or 0 for p in properties])

        result.append({
            "region_name": r.region,
            "total_properties": total_properties,
            "total_rooms": total_rooms
        })

    return result
