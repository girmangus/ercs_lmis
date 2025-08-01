# apps/ercs_lmis/ercs_lmis/ethiopian_red_cross_society_land_management_information_system/api/tenants.py

import frappe

def generate_tenant_id(doc, method=None):
    if not doc.name or doc.name.startswith("New"):
        last_id = frappe.db.sql("""
            SELECT MAX(CAST(SUBSTRING(name, 3) AS UNSIGNED))
            FROM `tabTenants`
            WHERE name LIKE 'T-%'
        """)[0][0]

        next_number = (last_id or 0) + 1
        doc.name = f"T-{str(next_number).zfill(10)}"
