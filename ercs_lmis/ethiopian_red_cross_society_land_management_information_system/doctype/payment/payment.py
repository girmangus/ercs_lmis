# Copyright (c) 2025, Rackmint System PLC and contributors
# For license information, please see license.txt

import frappe
from frappe.model.document import Document

class Payment(Document):
    def before_insert(self):
        # 1. Ensure zone and region are set first
        self.set_zone_and_region()
        self.generate_payment_reference()
        # Log to confirm before_insert is called and what's happening
    # def on_update(self):
    #     self.reference_generation()
        # Log to confirm before_insert is called and what's happening
    
    # def validate(self):
    #     # Step 1: Validate a linked invoice is provided on the Payment document itself
    #     if not self.invoice:
    #         frappe.throw("A linked Invoice is required to process this Payment.")

    #     invoice_doc = frappe.get_doc("Invoice", self.invoice)
    #     invoice_number = invoice_doc.invoice_number or self.invoice  # fallback if empty

    #     # NEW CHECK: Verify that the linked Invoice document actually exists in the system
    #     try:
    #         frappe.get_doc("Invoice", self.invoice)
    #     except frappe.DoesNotExistError:
        
    #         frappe.throw(f"Error: Linked Invoice '{invoice_number}' not found. Payment cannot be saved as the invoice document does not exist.")
    #     except Exception as e:
        
    #         frappe.throw(f"An unexpected error occurred while verifying the linked invoice '{invoice_number}': {e}. Payment cannot be saved.")


    #     # Step 2: Look for the invoice in the "Billing Schedule" child table of Lease Agreement
    #     billing_schedule_entries = frappe.db.get_all(
    #         "Billing Schedule", # Correct DocType name for the child table
    #         filters={"invoice": self.invoice},
    #         fields=["name", "parent", "status"] # 'parent' will give the Lease Agreement name
    #     )

    #     # Apply requirement 2: If the invoice is not found in the billing schedule
    #     if not billing_schedule_entries:
    #         frappe.throw(f"Invoice **{invoice_number}** is not found in any Lease Agreement's billing schedule. Payment cannot be saved.")

    #     # Assuming an invoice should correspond to only one entry in one billing schedule for simplicity
    #     billing_schedule_item_info = billing_schedule_entries[0]
    #     lease_agreement_name = billing_schedule_item_info.parent


    #     # Step 3: Check for already processed status in the billing schedule
    #     # Prevent saving if the billing schedule entry is already marked Paid or Cancelled
    #     if billing_schedule_item_info.status in ["Paid", "Cancelled"]:
    #         frappe.throw(f"Invoice **{invoice_number}** is already marked as '{billing_schedule_item_info.status}' in the billing schedule. Payment cannot be saved or re-processed.")

    #     # --- Proceed with updates only if all validations pass ---
    #     try:
    #         # Step 4: Update Billing Schedule entry status to 'Paid'
    #         lease_agreement = frappe.get_doc("Lease Agreement", lease_agreement_name)
    #         updated_in_schedule = False
    #         tenant = frappe.get_doc("Tenants", lease_agreement.tenant)
    #         tenant_name = tenant.tenant_name or "Unknown Tenant"
    #         # tenant_name = lease_agreement.tenant_name or "Unknown Tenant"

        
    #         for item in lease_agreement.billing_schedule:
    #             if item.invoice == self.invoice:
    #                 item.status = "Paid"
    #                 updated_in_schedule = True
    #                 frappe.msgprint(f"Billing schedule entry for Invoice **{invoice_number}** in Lease Agreement **{lease_agreement.name}**  for tenant **{tenant_name}** updated to **Paid**.")
    #                 break

    #         if updated_in_schedule:
    #             lease_agreement.save(ignore_permissions=True)
    #         else:
    #             # This case should ideally not happen if billing_schedule_entries was not empty
    #             frappe.throw("Critical error during billing schedule update. Please contact support.")

    #     except frappe.DoesNotExistError:
    #         frappe.throw(f"Error: Lease Agreement '{lease_agreement_name}' not found. Cannot update billing schedule.")
    #     except Exception as e:
    #         frappe.throw(f"Unexpected error occurred while updating billing schedule: {e}")

    #     try:
    #         # Step 5: Update Invoice status to 'Paid'
    #         invoice_doc = frappe.get_doc("Invoice", self.invoice)

    #         if invoice_doc.status not in ["Paid", "Cancelled"]: # Avoid re-updating if already Paid/Cancelled
    #             invoice_doc.db_set("status", "Paid")
    #             frappe.msgprint(f"Invoice **{invoice_number}** status updated to **Paid**.")
    #         else:
    #             frappe.msgprint(f"Invoice **{invoice_number}** status is already '{invoice_doc.status}'. No change needed.", indicator='blue')
    #     except frappe.DoesNotExistError:
    #         frappe.throw(f"Error: Linked Invoice '{invoice_number}' not found during status update. Payment cannot be saved.")
    #     except Exception as e:
    #         frappe.throw(f"Unexpected error occurred while updating Invoice: {e}")

    #     # # Step 6: Generate Payment Reference (doc.name) AFTER successful updates
    #     # if not self.name or (hasattr(self, 'payment_reference') and not self.payment_reference):
    #     #     from ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.custom_naming_series import generate_custom_name
            
    #     #     # generated_payment_ref = generate_custom_name(self, "payment")
    #     #     self.payment_reference = generate_custom_name(self, "payment")

    #     #     frappe.msgprint(f"Payment Reference generated: {generated_payment_ref}", indicator='green')
    #     # else:
    #     #     frappe.msgprint(f"Payment Reference '{self.name}' already exists. No new reference generated.", indicator='blue')
    def validate(self):
        """Process payment and update related documents"""
        # Set processing flag to prevent billing schedule regeneration
        frappe.flags.in_payment_processing = True
        
        try:
            # 1. Validate invoice exists and get current status
            if not self.invoice:
                frappe.throw("A linked Invoice is required to process this Payment.")

            invoice_doc = frappe.get_doc("Invoice", self.invoice)
            invoice_number = invoice_doc.invoice_number or self.invoice
            
            # 2. First check invoice status (faster check than querying billing schedule)
            if invoice_doc.status in ["Paid", "Cancelled"]:
                frappe.throw(f"Invoice {invoice_number} is already {invoice_doc.status}.")

            # 3. Now check billing schedule status
            billing_schedule = frappe.db.get_value(
                "Billing Schedule",
                {"invoice": self.invoice},
                ["status", "parent"],
                as_dict=True
            )

            if not billing_schedule:
                frappe.throw(f"Invoice {invoice_number} not found in any billing schedule.")

            # 4. Verify billing schedule status matches invoice status
            if billing_schedule.status == "Paid" and invoice_doc.status != "Paid":
                # Handle inconsistent state - log error and prevent payment
                frappe.log_error(
                    f"Invoice {invoice_number} status mismatch - "
                    f"Billing Schedule: Paid, Invoice: {invoice_doc.status}",
                    "Payment Validation Error"
                )
                frappe.throw(
                    f"Invoice {invoice_number} shows as paid in billing schedule but unpaid in invoice. "
                    "Please contact support to resolve this inconsistency."
                )
            elif billing_schedule.status in ["Paid", "Cancelled"]:
                frappe.throw(f"Invoice {invoice_number} is already {billing_schedule.status}.")

            # 5. Update billing schedule status
            lease = frappe.get_doc("Lease Agreement", billing_schedule.parent)
            updated = False
            
            for item in lease.billing_schedule:
                if item.invoice == self.invoice:
                    item.status = "Paid"
                    updated = True
                    break
                    
            if not updated:
                frappe.throw("Critical error during billing schedule update. Please contact support.")
                
            lease.save(ignore_permissions=True)
            
            # 6. Update invoice status in same transaction
            invoice_doc.db_set("status", "Paid")
            frappe.msgprint(f"Payment processed successfully for invoice {invoice_number}")
            
        except frappe.DoesNotExistError as e:
            frappe.throw(f"Document not found: {str(e)}")
        except Exception as e:
            frappe.log_error(f"Payment processing failed: {str(e)}")
            frappe.throw("An error occurred while processing payment. Please try again or contact support.")
        finally:
            frappe.flags.in_payment_processing = False

    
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

  
    def generate_payment_reference(self):
            """Generate unique payment reference number"""
            # Only generate if name not set and payment_reference field exists
            if not self.name and (hasattr(self, 'payment_reference') or 
                                self.meta.has_field('payment_reference')):
                # from ercs_lmis.api.custom_naming_series import generate_custom_name
                from ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.custom_naming_series \
                import generate_custom_name
                ref = generate_custom_name(self, "payment")
                self.payment_reference = ref
                frappe.msgprint(f"Payment Reference: {ref}", indicator="green")