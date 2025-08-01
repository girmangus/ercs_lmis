import frappe
from frappe.utils import getdate
from ercs_lmis.ethiopian_red_cross_society_land_management_information_system.api.custom_naming_series import generate_custom_name

def create_custom_invoice(tenant, billing_date, due_date, amount, billing_period, lease, zone, region):
    """Create invoice with additional validation"""
    # Check if this invoice already exists and is paid
    existing_invoice = frappe.db.get_value("Invoice", 
        {"billing_period": billing_period},
        ["name", "status"], as_dict=True)
        
    # if existing_invoice and existing_invoice.status == "Paid":
        # frappe.throw(f"An paid invoice already exists for this period: {existing_invoice.name}")
    
    # Rest of your invoice creation logic...
    # def create_custom_invoice(tenant, billing_date, due_date, amount, billing_period, lease, zone=None, region=None):
    try:
        # Ensure all required fields are provided
        if not tenant or not lease or not billing_date or not amount:
            frappe.throw("Missing required fields to generate invoice (tenant, lease, billing_date, or amount).")

        invoice = frappe.new_doc("Invoice")
        invoice.tenant = tenant
        invoice.lease_agreement = lease
        invoice.billing_date = getdate(billing_date)
        invoice.due_date = getdate(due_date)
        invoice.amount = amount
        invoice.billing_period = billing_period
        invoice.status = "Unpaid"
        invoice.items = f"Rent for Lease {lease}"
        invoice.zone = zone
        invoice.region = region

        # Determine invoice status: Overdue if due_date is past today
        today = getdate()
        if getdate(due_date) < today:
            invoice.status = "Overdue"
        else:
            invoice.status = "Unpaid"

        # Generate and assign a custom invoice number
        # invoice.invoice_number = generate_custom_name(invoice, "invoice")
    
        # Save the invoice
        invoice.insert(ignore_permissions=True)

        # Optionally submit if needed
        # invoice.submit()

        return invoice

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), "Invoice Creation Failed")
        frappe.throw(f"Failed to create invoice: {str(e)}")
