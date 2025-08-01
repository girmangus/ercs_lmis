# Copyright (c) 2025, Rackmint System PLC and contributors
# For license information, please see license.txt


import frappe

def execute(filters=None):
    columns = [
        {"label": "Region", "fieldname": "region", "fieldtype": "Data", "width": 200},
        {"label": "Total Properties", "fieldname": "total_properties", "fieldtype": "Int", "width": 150},
        {"label": "Total Rooms", "fieldname": "total_rooms", "fieldtype": "Int", "width": 150},
    ]

    data = frappe.db.sql("""
        SELECT
            r.region AS region,
            COUNT(DISTINCT p.name) AS total_properties,
            COUNT(ro.name) AS total_rooms
        FROM `tabRegions` r
        LEFT JOIN `tabProperties` p ON p.region = r.name
        LEFT JOIN `tabRooms` ro ON ro.property = p.name
        GROUP BY r.name
        ORDER BY r.name
    """, as_dict=True)

    return columns, data
