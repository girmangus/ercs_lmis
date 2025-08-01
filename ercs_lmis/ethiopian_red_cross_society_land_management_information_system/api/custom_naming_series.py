import frappe
from frappe.utils import cint
from frappe.model.naming import make_autoname

def generate_custom_name(doc, doc_type_for_counter):
    """
    Generic function to generate custom name for Invoice or Payment based on Region/Zone.
    doc_type_for_counter can be 'invoice' or 'payment'.
    This function sets doc.name directly.
    """
    if not doc.zone or not doc.region:
        frappe.throw(f"Please select both Zone and Region for the {doc.doctype}.")

    region_abbr = frappe.db.get_value("Regions", doc.region, "abbreviation")
    zone_abbr = frappe.db.get_value("Zones", doc.zone, "abbreviation")

    if not region_abbr:
        frappe.throw(f"Region '{doc.region}' does not have an abbreviation set. Please update the Region DocType.")
    if not zone_abbr:
        frappe.throw(f"Zone '{doc.zone}' does not have an abbreviation set. Please update the Zone DocType.")

    prefix = f"{region_abbr.upper()}{zone_abbr.upper()}"
    next_seq = 0

    try:
        # Get the Zone Naming Series Counter document for the current zone.
        # Use frappe.get_doc with for_update=True to lock the row.
        counter_doc = frappe.get_doc("Zone Naming Series Counter", {"zone": doc.zone}, for_update=True)

    except frappe.DoesNotExistError:
        # If no counter exists for this zone, create a new one using Frappe's ORM.
        counter_doc = frappe.new_doc("Zone Naming Series Counter")
        counter_doc.zone = doc.zone
        counter_doc.last_invoice_seq = 0
        counter_doc.last_payment_seq = 0
        
        # This insert happens within the current transaction context if it's a hook,
        # or initiates a new one if it's a standalone API call.
        # No explicit START TRANSACTION needed here.
        counter_doc.insert(ignore_permissions=True, ignore_if_duplicate=True) 
        # ignore_if_duplicate added as a safeguard if race condition causes two inserts.
        
        # After inserting, reload to ensure we have the latest state (especially if ignore_if_duplicate)
        counter_doc = frappe.get_doc("Zone Naming Series Counter", {"zone": doc.zone}, for_update=True)


    # Determine the current sequence field based on doc_type_for_counter
    current_seq_field = f"last_{doc_type_for_counter}_seq"

    # Get the current sequence and increment it
    current_seq = cint(counter_doc.get(current_seq_field))
    next_seq = current_seq + 1

    # Update the sequence in the counter document
    counter_doc.set(current_seq_field, next_seq)
    
    # Save the counter document. Frappe handles the transaction.
    # We do not need update_timestamps=False here either.
    counter_doc.save(ignore_permissions=True) 

    # Format the sequence
    formatted_seq = f"{next_seq:06d}"

    # Construct the final name and assign to doc.name
    doc.name = f"{prefix}-{formatted_seq}"
    
    frappe.msgprint(f"Generated {doc.doctype} ID: {doc.name}", alert=True) # Removed from here to avoid duplicate messages
    # --- ADD THIS LINE IF 'payment_reference' IS A SEPARATE CUSTOM FIELD ---
    # This checks if the document is a Payment AND if it has a field named 'payment_reference'
    # if doc.doctype == "Payment" and hasattr(doc, 'payment_reference'):
    if doc.doctype == "Invoice" and doc.meta.has_field("payment_reference"):    
        doc.payment_reference = doc.name
    # ----------------------------------------------------------------------
    # --- ADD THIS LINE IF 'payment_reference' IS A SEPARATE CUSTOM FIELD ---
    # This checks if the document is a Payment AND if it has a field named 'payment_reference'
    # if doc.doctype == "Invoice" and hasattr(doc, 'invoice_number'):
    if doc.doctype == "Invoice" and doc.meta.has_field("invoice_number"):    
        doc.invoice_number = doc.name
    # ----------------------------------------------------------------------
    
    return doc.name
    
# These functions are designed to be DocType hooks
def set_invoice_name(doc, method):
    generate_custom_name(doc, "invoice")

def set_payment_name(doc, method):
    generate_custom_name(doc, "payment")