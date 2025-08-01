# Copyright (c) 2025, Rackmint System PLC and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class Tenants(Document):
    # def validate(self):
    #     self.generate_tenant_id()

    # def generate_tenant_id(self):
    #  if not self.tenant_id or self.tenant_id.startswith("New"):
    #         last_id = frappe.db.sql("""
    #             SELECT MAX(CAST(SUBSTRING(tenant_id, 3) AS UNSIGNED))
    #             FROM `tabTenants`
    #             WHERE tenant_id LIKE 'T-%'
    #         """)[0][0]

    #         next_number = (last_id or 0) + 1
    #         self.tenant_id = f"T-{str(next_number).zfill(10)}"
    # pass
    def before_insert(self):
        self.set_zone_and_region()

    def set_zone_and_region(self):
        # Call your existing method from api.permission_query
        from ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.permission_query import get_user_default_zone_region

        zone_info = get_user_default_zone_region()

        if not zone_info:
            frappe.throw("Unable to determine zone/region for current user.")

        if zone_info.get("assignment_type") in ["Zonal", "Regional"]:
            self.zone = zone_info.get("zone")
            self.region = zone_info.get("region")
        elif zone_info.get("assignment_type") == "HQ":
            # Optional: let HQ users select manually or set a default
            pass
        else:
            frappe.throw("User is not assigned to any zone or region.")
