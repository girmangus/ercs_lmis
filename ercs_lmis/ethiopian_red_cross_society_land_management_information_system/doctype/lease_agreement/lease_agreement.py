# Copyright (c) 2025, Rackmint System PLC and contributors
# For license information, please see license.txt

import frappe
from ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.invoice import create_custom_invoice
from frappe.model.document import Document
from frappe.utils import nowdate, getdate, add_months, get_first_day, get_last_day, formatdate
from dateutil.relativedelta import relativedelta
from frappe.utils import get_url_to_form
from frappe.utils.pdf import get_pdf
from frappe import _
from datetime import timedelta 

class LeaseAgreement(Document):
    def before_insert(self):
        self.set_zone_and_region()

    def before_save(self):
        self.update_leased_room_status() 

    def validate(self):
        self.ensure_rooms_are_available()
        # Only generate billing schedule if not processing payment
        # if not frappe.flags.in_payment_processing:
        # self.generate_billing_schedule()
    

    def update_leased_room_status(self):
        # Get rooms that were previously linked to this lease agreement (before this save operation)
        existing_linked_rooms_from_db = []
        if self.name: # Only query if it's an existing document being updated
            existing_linked_rooms_from_db = frappe.get_all(
                "Rooms",
                filters={"lease_agreement": self.name},
                pluck="name"
            )

        # Get the set of room names currently specified in the 'leased_rooms' child table for this save
        newly_specified_room_names = {row.room for row in self.leased_rooms if row.room}

        # 1. Identify and release rooms that were previously leased by this agreement but are no longer in the child table
        rooms_to_release = [
            room_name for room_name in existing_linked_rooms_from_db
            if room_name not in newly_specified_room_names
        ]

        for room_name in rooms_to_release:
            frappe.db.set_value("Rooms", room_name, {"status": "Available", "lease_agreement": None})

        # 2. Update status and lease_agreement for rooms currently in the child table (newly added or existing)
        for room_name in newly_specified_room_names:
            current_room_doc = frappe.get_doc("Rooms", room_name)
            
            if current_room_doc.status != "Leased" or current_room_doc.lease_agreement != self.name:
                frappe.db.set_value("Rooms", room_name, {"status": "Leased", "lease_agreement": self.name})

    def ensure_rooms_are_available(self):
        current_lease_agreement_name = self.name

        rooms_leased_by_this_agreement = []
        if current_lease_agreement_name:
            rooms_leased_by_this_agreement = frappe.get_all(
                "Rooms",
                filters={"lease_agreement": current_lease_agreement_name},
                pluck="name"
            )

        for row in self.leased_rooms:
            if not row.room:
                continue

            room_status = frappe.db.get_value("Rooms", row.room, "status")

            if room_status == "Available":
                pass
            elif room_status == "Leased":
                if row.room in rooms_leased_by_this_agreement:
                    pass
                else:
                    frappe.log_error(f"LeaseAgreement {self.name}: Room '{row.room}' is 'Leased' by another agreement or not linked to this one. Throwing error.", "LeaseAgreementValidationDebug")
                    frappe.throw(f"Room '{row.room}' is not available. It is currently marked as '{room_status}'.")
            else:
                frappe.log_error(f"LeaseAgreement {self.name}: Room '{row.room}' has status '{room_status}'. Not 'Available' or 'Leased' by this agreement. Throwing error.", "LeaseAgreementValidationDebug")
                frappe.throw(f"Room '{row.room}' is not available. It is currently marked as '{room_status}'.")

    def on_cancel(self):
        self.release_leased_rooms()

    def release_leased_rooms(self):
        for row in self.leased_rooms:
            if row.room:
                frappe.db.set_value("Rooms", row.room, {"status": "Available", "lease_agreement": None})

    def set_zone_and_region(self):
        from ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.permission_query import get_user_default_zone_region

        zone_info = get_user_default_zone_region()

        if not zone_info:
            frappe.throw("Unable to determine zone/region for current user.")

        if zone_info.get("assignment_type") in ["Zonal", "Regional"]:
            self.zone = zone_info.get("zone")
            self.region = zone_info.get("region")
        elif zone_info.get("assignment_type") == "HQ":
            pass
        else:
            frappe.throw("User is not assigned to any zone or region.")


# @frappe.whitelist()
# def generate_billing_schedule(doc, method=None):
#     """
#     Called after Lease Agreement is inserted.
#     Generates billing schedule and linked invoices based on frequency.
#     """
#     doc = frappe.get_doc("Lease Agreement", doc.name)

#     if doc.docstatus == 1 or frappe.flags.in_payment_processing:
#         return

#     if not doc.lease_start_date or not doc.lease_end_date:
#         frappe.throw("Please set both Lease Start Date and Lease End Date.")
#         return

#     frequency_map = {
#         "Monthly": 1,
#         "by 3 Months": 3,
#         "Semi Annual": 6,
#         "Annual": 12,
#     }

#     start_date = getdate(doc.lease_start_date)
#     end_date = getdate(doc.lease_end_date)
#     frequency = doc.payment_frequency
#     monthly_total = doc.payment_amount or 0

#     if frequency == "other":
#         frappe.msgprint("Payment Frequency is 'other', skipping automatic billing schedule generation.")
#         return

#     # Clear any billing schedule (though it should be empty after insert)
#     doc.set("billing_schedule", [])

#     # --- Lump Sum Handling ---
#     if frequency == "Lump Sum":
#         months = (end_date.year - start_date.year) * 12 + (end_date.month - start_date.month) + 1
#         amount_to_bill = monthly_total * months

#         try:
#             invoice = create_custom_invoice(
#                 tenant=doc.tenant,
#                 billing_date=start_date,
#                 due_date=start_date,
#                 amount=amount_to_bill,
#                 billing_period=f"{formatdate(start_date)} - {formatdate(end_date)}",
#                 lease=doc.name,
#                 zone=doc.zone,
#                 region=doc.region
#             )

#             doc.append("billing_schedule", {
#                 "billing_date": start_date,
#                 "amount": amount_to_bill,
#                 "status": "Unpaid",
#                 "invoice": invoice.name
#             })

#             doc.save(ignore_permissions=True)
#             frappe.msgprint(f"Generated invoice {invoice.invoice_number} for Lump Sum billing.")
#             return

#         except Exception as e:
#             frappe.throw(f"Unable to create invoice for Lump Sum billing. Error: {str(e)}")

#     # --- Periodic Billing ---
#     interval = frequency_map.get(frequency)
#     if not interval:
#         frappe.throw(f"Invalid payment frequency: {frequency}")
#         return

#     current_date = start_date
#     while current_date <= end_date:
#         next_date = add_months(current_date, interval)
#         months_to_bill = interval

#         if next_date > end_date:
#             months_to_bill = (end_date.year - current_date.year) * 12 + (end_date.month - current_date.month) + 1
#             if months_to_bill <= 0:
#                 break

#         amount_to_bill = monthly_total * months_to_bill
#         period_end_date = add_months(current_date, months_to_bill) - timedelta(days=1)
#         if period_end_date > end_date:
#             period_end_date = end_date

#         billing_period_str = f"{formatdate(current_date)} - {formatdate(period_end_date)}"

#         try:
#             invoice = create_custom_invoice(
#                 tenant=doc.tenant,
#                 billing_date=current_date,
#                 due_date=current_date,
#                 amount=amount_to_bill,
#                 billing_period=billing_period_str,
#                 lease=doc.name,
#                 zone=doc.zone,
#                 region=doc.region
#             )

#             doc.append("billing_schedule", {
#                 "billing_date": current_date,
#                 "amount": amount_to_bill,
#                 "status": "Unpaid",
#                 "invoice": invoice.name
#             })

#         except Exception as e:
#             frappe.log_error(frappe.get_traceback(), "Invoice Generation Failed")
#             frappe.throw(f"Failed to create invoice for {billing_period_str}. Error: {str(e)}")

#         current_date = next_date

#     # Save after appending all schedule items
#     doc.save(ignore_permissions=True)
#     frappe.msgprint("Billing schedule generated successfully.")

@frappe.whitelist()
def generate_billing_schedule(doc, method=None):
    """
    Called after Lease Agreement is inserted.
    Generates billing schedule and linked invoices based on frequency.
    Also deletes any previous unpaid invoices not linked to the billing schedule.
    """
    doc = frappe.get_doc("Lease Agreement", doc.name)

    if doc.docstatus == 1 or frappe.flags.in_payment_processing:
        return

    if not doc.lease_start_date or not doc.lease_end_date:
        frappe.throw("Please set both Lease Start Date and Lease End Date.")
        return

    # 🔴 Cleanup unlinked unpaid invoices before generating new ones
    delete_unlinked_unpaid_invoices_internal(doc)

    frequency_map = {
        "Monthly": 1,
        "by 3 Months": 3,
        "Semi Annual": 6,
        "Annual": 12,
    }

    start_date = getdate(doc.lease_start_date)
    end_date = getdate(doc.lease_end_date)
    frequency = doc.payment_frequency
    monthly_total = doc.payment_amount or 0

    if frequency == "other":
        frappe.msgprint("Payment Frequency is 'other', skipping automatic billing schedule generation.")
        return

    doc.set("billing_schedule", [])

    if frequency == "Lump Sum":
        months = (end_date.year - start_date.year) * 12 + (end_date.month - start_date.month) + 1
        amount_to_bill = monthly_total * months

        try:
            invoice = create_custom_invoice(
                tenant=doc.tenant,
                billing_date=start_date,
                due_date=start_date,
                amount=amount_to_bill,
                billing_period=f"{formatdate(start_date)} - {formatdate(end_date)}",
                lease=doc.name,
                zone=doc.zone,
                region=doc.region
            )

            doc.append("billing_schedule", {
                "billing_date": start_date,
                "amount": amount_to_bill,
                "status": "Unpaid",
                "invoice": invoice.name
            })

            doc.save(ignore_permissions=True)
            frappe.msgprint(f"Generated invoice {invoice.invoice_number} for Lump Sum billing.")
            return

        except Exception as e:
            frappe.throw(f"Unable to create invoice for Lump Sum billing. Error: {str(e)}")

    interval = frequency_map.get(frequency)
    if not interval:
        frappe.throw(f"Invalid payment frequency: {frequency}")
        return

    current_date = start_date
    while current_date <= end_date:
        next_date = add_months(current_date, interval)
        months_to_bill = interval

        if next_date > end_date:
            months_to_bill = (end_date.year - current_date.year) * 12 + (end_date.month - current_date.month) + 1
            if months_to_bill <= 0:
                break

        amount_to_bill = monthly_total * months_to_bill
        period_end_date = add_months(current_date, months_to_bill) - timedelta(days=1)
        if period_end_date > end_date:
            period_end_date = end_date

        billing_period_str = f"{formatdate(current_date)} - {formatdate(period_end_date)}"

        try:
            invoice = create_custom_invoice(
                tenant=doc.tenant,
                billing_date=current_date,
                due_date=current_date,
                amount=amount_to_bill,
                billing_period=billing_period_str,
                lease=doc.name,
                zone=doc.zone,
                region=doc.region
            )

            doc.append("billing_schedule", {
                "billing_date": current_date,
                "amount": amount_to_bill,
                "status": "Unpaid",
                "invoice": invoice.name
            })

        except Exception as e:
            frappe.log_error(frappe.get_traceback(), "Invoice Generation Failed")
            frappe.throw(f"Failed to create invoice for {billing_period_str}. Error: {str(e)}")

        current_date = next_date

    doc.save(ignore_permissions=True)
    frappe.msgprint("Billing schedule generated successfully.")


def delete_only_unlinked_unpaid_invoices(doc):
    """
    Delete only unpaid invoices that are NOT linked in billing_schedule
    for the current Lease Agreement.
    """
    # Get invoice names already in billing_schedule
    valid_invoices = {row.invoice for row in doc.billing_schedule if row.invoice}

    # Find all invoices tied to this lease
    all_invoices = frappe.get_all("Invoice",  # Use your real invoice Doctype name
        filters={"lease": doc.name},
        fields=["name", "status"]
    )

    for inv in all_invoices:
        if inv["name"] not in valid_invoices and inv["status"] == "Unpaid":
            try:
                invoice_doc = frappe.get_doc("Invoice", inv["name"])
                if invoice_doc.docstatus == 1:
                    invoice_doc.cancel()
                invoice_doc.delete()
                frappe.logger().info(f"Deleted unlinked unpaid invoice: {inv['name']}")
            except Exception as e:
                frappe.log_error(frappe.get_traceback(), f"Failed to delete invoice {inv['name']}")

@frappe.whitelist()
def generate_lease_agreement_number(doc, method=None):
    """Generate unique lease agreement ID like REG-ZON-0000000001"""
    if doc.lease_agreement_no:
        return  # Already set

    # Get abbreviations
    region_abbr = frappe.db.get_value("Regions", doc.region, "abbreviation") or "REG"
    zone_abbr = frappe.db.get_value("Zones", doc.zone, "abbreviation") or "ZON"

    # Generate sequence
    last_id = frappe.db.sql(
        """
        SELECT lease_agreement_no FROM `tabLease Agreement`
        WHERE lease_agreement_no LIKE %s
        ORDER BY lease_agreement_no DESC LIMIT 1
        """, (f"{region_abbr}-{zone_abbr}-%",)
    )

    if last_id:
        last_number = int(last_id[0][0].split("-")[-1])
        next_number = last_number + 1
    else:
        next_number = 1

    padded_number = str(next_number).zfill(10)
    custom_id = f"{region_abbr}-{zone_abbr}-{padded_number}"

    doc.lease_agreement_no = custom_id
