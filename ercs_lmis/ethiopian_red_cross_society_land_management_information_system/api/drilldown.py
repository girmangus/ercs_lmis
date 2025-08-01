import frappe

@frappe.whitelist()
def get_regions():
    return frappe.get_all("Regions", fields=["name", "region"])

@frappe.whitelist()
def get_zones(region):
    return frappe.get_all("Zones", filters={"region": region}, fields=["name", "zone"])

@frappe.whitelist()
def get_properties(zone):
    return frappe.get_all("Properties", filters={"zone": zone}, fields=["name", "property_name", "building_type"])

@frappe.whitelist()
def get_rooms(property_name):
    return frappe.get_all("Rooms", filters={"property": property_name}, fields=["name", "room_code", "size", "status"])

@frappe.whitelist()
# def get_lease_info(room):
#     leases = frappe.get_all("Lease Agreement", filters={"room": room}, fields=["name", "tenant", "lease_start_date", "lease_end_date"])
#     results = []
#     for lease in leases:
#         tenant_name = frappe.db.get_value("Tenants", lease.tenant, "tenant_name")
#         results.append({
#             "lease_id": lease.name,
#             "tenant_name": tenant_name,
#             "start_date": lease.start_date,
#             "end_date": lease.end_date
#         })
#     return results
def get_lease_info(room):
    """Fetch all lease agreements linked to a specific room, along with tenant details."""
    
    # Get all leases for the given room
    leases = frappe.get_all(
        "Lease Agreement",
        filters={"room": room},
        fields=["name", "tenant", "lease_start_date", "lease_end_date"]
    )
    
    if not leases:
        return []  # Return empty list if no leases exist
    
    # Fetch tenant names in bulk for optimization
    tenant_names = frappe.get_all(
        "Tenant",
        filters={"name": ["in", [lease.tenant for lease in leases if lease.tenant]]},
        fields=["name", "tenant_name"]
    )
    tenant_name_map = {tenant.name: tenant.tenant_name for tenant in tenant_names}
    
    # Prepare results
    results = []
    for lease in leases:
        results.append({
            "lease_id": lease.name,
            "tenant_name": tenant_name_map.get(lease.tenant, "No Tenant"),
            "start_date": lease.lease_start_date,
            "end_date": lease.lease_end_date
        })
    
    return results