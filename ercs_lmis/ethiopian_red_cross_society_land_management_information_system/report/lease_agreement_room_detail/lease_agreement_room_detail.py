# Copyright (c) 2025, Rackmint System PLC and contributors
# For license information, please see license.txt

# Copyright (c) 2025, Rackmint System PLC
# For license information, please see license.txt
from ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.permission_query import get_user_default_zone_region

import frappe

def execute(filters=None):
    columns = get_columns()
    data = get_data(filters)
    return columns, data

def get_columns():
    return [
        {"label": "Region", "fieldname": "region", "fieldtype": "Data", "width": 120},
        {"label": "Zone", "fieldname": "zone", "fieldtype": "Data", "width": 120},
        {"label": "Tenant", "fieldname": "tenant_id", "fieldtype": "Link", "options": "Tenants", "width": 150},
		{"label": "Tenant Name", "fieldname": "tenant_name", "fieldtype": "Data", "width": 180},
        {"label": "Lease Agreement", "fieldname": "lease_name", "fieldtype": "Link", "options": "Lease Agreement", "width": 50},
        {"label": "Property", "fieldname": "property", "fieldtype": "Data", "width": 140},
        {"label": "Room", "fieldname": "room", "fieldtype": "Data", "width": 100},
        {"label": "Monthly Rent", "fieldname": "rent", "fieldtype": "Currency", "width": 100},
        {"label": "Start Date", "fieldname": "start_date", "fieldtype": "Date", "width": 100},
        {"label": "End Date", "fieldname": "end_date", "fieldtype": "Date", "width": 100},
        {"label": "Status", "fieldname": "status", "fieldtype": "Data", "width": 90},
    ]

def get_data(filters):
    user = frappe.session.user
    assignment = get_user_default_zone_region()

    conditions = ""

    # 🔒 Apply permission logic based on user assignment type
    if assignment["assignment_type"] == "Zonal" and assignment["zone"]:
        filters["zone"] = assignment["zone"]  # Enforce this zone
        conditions += " AND la.zone = %(zone)s"

    elif assignment["assignment_type"] == "Regional" and assignment["region"]:
        filters["region"] = assignment["region"]  # Enforce this region
        conditions += " AND la.region = %(region)s"

    # HQ: no restrictions

    # 🔍 Apply user-selected filters from report UI
    if filters.get("region"):
        conditions += " AND la.region = %(region)s"
    if filters.get("zone"):
        conditions += " AND la.zone = %(zone)s"
    if filters.get("tenant"):
        conditions += " AND t.tenant = %(tenant)s"
    if filters.get("property"):
        conditions += " AND p.name = %(property)s"
    if filters.get("room"):
        conditions += " AND r.name = %(room)s"
    if filters.get("start_date"):
        conditions += " AND la.lease_start_date >= %(start_date)s"
    if filters.get("end_date"):
        conditions += " AND la.lease_end_date <= %(end_date)s"

    return frappe.db.sql("""
        SELECT
            re.region AS region,
            z.zone AS zone,
            t.name AS tenant_id,
            t.tenant_name AS tenant_name,
            la.name AS lease_name,
            p.property_name AS property,
            r.room_code AS room,
            lr.monthly_total AS rent,
            la.lease_start_date AS start_date,
            la.lease_end_date AS end_date,
            la.status
        FROM `tabLease Agreement` la
        LEFT JOIN `tabTenants` t ON la.tenant = t.name
        LEFT JOIN `tabLeased Rooms` lr ON lr.parent = la.name
        LEFT JOIN `tabRooms` r ON lr.room = r.name
        LEFT JOIN `tabProperties` p ON r.property = p.name
        LEFT JOIN `tabRegions` re ON re.name = la.region
        LEFT JOIN `tabZones` z ON z.name = la.zone
        WHERE la.docstatus < 2 {conditions}
        ORDER BY re.region, z.zone, t.tenant_name
    """.format(conditions=conditions), filters, as_dict=True)
