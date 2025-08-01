import frappe
from frappe.utils import today

def generate_invoices(lease_name):
    lease = frappe.get_doc("Lease Agreement", lease_name)

    customer = lease.tenant  # You can map to a Customer Doctype if needed
    if not customer:
        frappe.throw("No tenant selected for Lease Agreement.")

    for billing in lease.billing_schedule:
        if billing.status == "Unpaid" and not billing.invoice:
            invoice = frappe.new_doc("Invoice")
            invoice.customer = customer
            invoice.due_date = billing.due_date
            invoice.posting_date = today()

            invoice.append("items", {
                "item_name": f"Rent for property {lease.property} (Lease: {lease.name})",
                "qty": 1,
                "rate": billing.amount,
                "description": f"Lease billing for {billing.due_date}"
            })

            invoice.insert()
            billing.invoice = invoice.name
            billing.status = "Invoiced"

    lease.save()


def lease_agreement_number(doc, method):
    if doc.lease_agreement_no:
        return  # already set

    if not doc.region or not doc.zone:
        frappe.throw("Region and Zone are required to generate Lease Agreement ID.")

    region_abbreviation = frappe.get_value("Regions", doc.region, "abbreviation") or doc.region
    zone_abbreviation = frappe.get_value("Zones", doc.zone, "abbreviation") or doc.zone

    # Base prefix
    prefix = f"{region_abbreviation.upper()}-{zone_abbreviation.upper()}"

    # Get latest matching ID
    last_id = frappe.db.sql("""
        SELECT lease_agreement_no FROM `tabLease Agreement`
        WHERE lease_agreement_no LIKE %s
        ORDER BY lease_agreement_no DESC
        LIMIT 1
    """, (f"{prefix}-%",), as_dict=True)

    if last_id:
        last_number = int(last_id[0].lease_agreement_no.split('-')[-1])
        new_number = last_number + 1
    else:
        new_number = 1

    doc.lease_agreement_no = f"{prefix}-{str(new_number).zfill(10)}"
