# Copyright (c) 2025, Rackmint System PLC and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class Properties(Document):

    def before_insert(self):
        # 1. Ensure zone and region are set first
        self.set_zone_and_region()
        # 2. Then generate the property code using the set zone and region
        # This is where the code should be generated for a new document.
        self.generate_and_set_property_code() # Call the RENAMED method

    def before_save(self):
        # The line 'self.property_code()' was the problem.
        # If you need any logic to run *before* save for both new and existing documents, put it here.
        # But do NOT call 'self.property_code()' or any method that is also a field name.
        # If you want to *update* the property code on every save (unusual for IDs),
        # you would call self.generate_and_set_property_code() here, but only if necessary (e.g., if region/zone changed).
        pass # Remove this line if you add other logic, otherwise it does nothing.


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
            

    def generate_and_set_property_code(self): # <--- This method HAS BEEN RENAMED
        # Ensure zone and region are set before proceeding
        if not self.zone or not self.region:
            frappe.throw("Zone or Region is missing. Cannot generate property code.")

        # Get abbreviations from Region and Zone
        # IMPORTANT: Verify your DocType names in Frappe are exactly "Region" and "Zone" (singular).
        region_abbr = frappe.db.get_value("Regions", self.region, "abbreviation")
        zone_abbr = frappe.db.get_value("Zones", self.zone, "abbreviation")

        # Provide fallback abbreviations and ensure they are uppercase
        region_abbr = (region_abbr if region_abbr else "XX").upper()
        zone_abbr = (zone_abbr if zone_abbr else "YY").upper()

        # Construct prefix (e.g., AA-BL)
        prefix = f"{region_abbr}-{zone_abbr}"

        # Find the max existing number for the same prefix
        # This query assumes 'property_code' is the field storing the unique ID.
        # It's crucial to query the actual field, not 'name' if 'property_code' is distinct.
        last_property = frappe.db.sql("""
            SELECT property_code FROM `tabProperties`
            WHERE property_code LIKE %s
            ORDER BY property_code DESC
            LIMIT 1
        """, (f"{prefix}-%",), as_dict=False) # as_dict=False returns tuples

        next_number = 1
        if last_property and last_property[0] and last_property[0][0]:
            last_code_str = last_property[0][0] # e.g., 'AA-BL-001'
            try:
                # Extract the numeric part after the last hyphen
                last_number = int(last_code_str.split("-")[-1])
                next_number = last_number + 1
            except (IndexError, ValueError):
                frappe.log_error(f"Failed to parse number from existing property code: {last_code_str}", "Property Code Parsing Error")
                # Fallback to 1 if parsing fails, but log it for debugging.

        # Format as 3-digit number with leading zeros
        generated_code = f"{prefix}-{next_number:03d}"

        # Assign the generated code to the 'property_code' field of the document.
        # This is where the value gets stored in your DocType field.
        self.property_code = generated_code
        frappe.msgprint(f"Generated Property Code: {self.property_code}", alert=True)
