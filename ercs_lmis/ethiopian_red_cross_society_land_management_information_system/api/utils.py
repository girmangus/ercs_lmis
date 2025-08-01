import frappe
from frappe.utils import nowdate, getdate, add_months, get_first_day, get_last_day, formatdate
import traceback
from dateutil.relativedelta import relativedelta
from frappe.utils import get_url_to_form
from frappe.utils.pdf import get_pdf
from frappe import _



# def update_overdue_bills():
#     # today = nowdate()
#     today = getdate(nowdate())  # converts '2025-07-17' to datetime.date

#     lease_agreements = frappe.get_all("Lease Agreement", fields=["name"])

#     for lease in lease_agreements:
#         doc = frappe.get_doc("Lease Agreement", lease.name)
#         has_overdue = False
#         updated = False

#         for row in doc.billing_schedule:
#             if row.billing_date and getdate(row.billing_date) < today and row.status == "Unpaid":
#             # if row.billing_date and row.billing_date < today and row.status == "Unpaid":

#                 row.status = "Overdue"
#                 has_overdue = True
#                 updated = True

#                 # Update Invoice too
#                 if row.invoice:
#                     invoice = frappe.get_doc("Invoice", row.invoice)
#                     if invoice.status == "Unpaid":
#                         invoice.status = "Overdue"
#                         invoice.save(ignore_permissions=True)

#         if updated:
#             doc.save(ignore_permissions=True)
#             frappe.db.commit()

#         if has_overdue:
#             # Create Frappe Notification Log (in-app alert)
#             frappe.publish_realtime("eval_js", {
#                 "message": f"Lease Agreement {doc.name} has overdue invoices."
#             })

#             # Optionally: Create a timeline comment
#             doc.add_comment("Comment", "Overdue invoices detected in this lease.")
            
#             # Optional: Send email manually
#             zone = doc.zone or get_zone_from_property(doc.property)
#             send_overdue_email_to_cashier(zone, doc.name)
            

def update_overdue_bills(lease_id=None):
    from frappe.utils import getdate, nowdate

    today = getdate(nowdate())

    # Fetch either all or a specific lease agreement
    if lease_id:
        lease_agreements = [{"name": lease_id}]
    else:
        lease_agreements = frappe.get_all("Lease Agreement", fields=["name"])

    for lease in lease_agreements:
        doc = frappe.get_doc("Lease Agreement", lease["name"])
        updated = False
        has_overdue = False

        for row in doc.billing_schedule:
            if row.billing_date and getdate(row.billing_date) < today and row.status == "Unpaid":
                row.status = "Overdue"
                updated = True
                has_overdue = True

                if row.invoice:
                    try:
                        invoice = frappe.get_doc("Invoice", row.invoice)
                        if invoice.status == "Unpaid":
                            invoice.status = "Overdue"
                            invoice.save(ignore_permissions=True)
                    except frappe.DoesNotExistError:
                        frappe.log_error(f"Invoice {row.invoice} not found", "Overdue Billing")

        if updated:
            doc.save(ignore_permissions=True)
            frappe.db.commit()

        if has_overdue:
            zone = doc.zone or get_zone_from_property(doc.property)
            send_overdue_email_to_cashier(zone, doc.name)


def get_zone_from_property(property_name):
    if not property_name:
        return None
    return frappe.db.get_value("Properties", property_name, "zone")

def send_overdue_email_to_cashier(zone, lease_agreement_name):
    # Step 1: Find users assigned to this zone
    assigned_users = frappe.get_all("User Zone Region Assignment", 
        filters={"zone": zone}, 
        fields=["user"])

    for user_record in assigned_users:
        user = user_record.user

        # Step 2: Check if this user has "Cashier" role
        roles = frappe.get_roles(user)
        if "Cashier" in roles:
            # Step 3: Send email
            frappe.sendmail(
                recipients=[user],
                subject=f"Overdue Billing Notice: Lease Agreement {lease_agreement_name}",
                message=f"Dear Cashier,<br><br>There is an overdue billing schedule for Lease Agreement <b>{lease_agreement_name}</b> in zone <b>{zone}</b>. Please take the necessary action.<br><br>Regards,<br>ERCS LMIS"
            )

@frappe.whitelist()
def send_tenant_invoice_email(invoice_name):
    invoice = frappe.get_doc("Invoice", invoice_name)

    # Get tenant email from linked Tenant record
    tenant = frappe.get_doc("Tenants", invoice.tenant)
    if not tenant.email:
        frappe.throw(_("No email address found for Tenant: {0}").format(tenant.name))

    # Prepare email content
    subject = f"Invoice for {invoice.billing_period}"
    message = f"""
        Dear {tenant.tenant_name},<br><br>
        Please find your invoice for the period <strong>{invoice.billing_period}</strong>.<br><br>
        <a href="{get_url_to_form('Invoice', invoice.name)}" target="_blank">View Your Invoice</a><br><br>
        Thank you,<br>
        ERCS LMIS Team
    """
    # Get PDF from print format
    html = frappe.get_print("invoice.doctype", invoice.name, print_format="Invoice Template")
    pdf_content = get_pdf(html)

    attachment = {
        "fname": f"Invoice_{invoice.name}.pdf",
        "fcontent": pdf_content
    }



    # Send the email
    try:
        frappe.sendmail(
            recipients=[tenant.email],
            subject=subject,
            message=message,
            reference_doctype="Invoice",
            reference_name=invoice.name,
            attachments=[attachment]
        )

        # ✅ Update email_sent field safely after submission using frappe.db.set_value
        frappe.db.set_value("Invoice", invoice.name, "email_sent", 1)
        frappe.msgprint(_("Email successfully sent to {0}").format(tenant.email))

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), _("Email Failed for Invoice {0}").format(invoice.name))
        frappe.throw(_("Failed to send email: {0}").format(str(e)))


@frappe.whitelist()
def send_payment_receipt_email(payment_entry_name):
    # Ensure input is a string
    payment_entry_name = str(payment_entry_name)

    # Fetch Payment
    payment_entry = frappe.get_doc("Payment", payment_entry_name)

    if not payment_entry.invoice:
        frappe.throw("This Payment is not linked to a Invoice.")
    invoice = frappe.get_doc("Invoice", payment_entry.invoice)

    # references = payment_entry.get("references")
    # if not references or not references[0].reference_name:
    #     frappe.throw("No Invoice linked to this Payment.")

    # # Get the Invoice
    # invoice = frappe.get_doc("Invoice", references[0].reference_name)
    tenant = frappe.get_doc("Tenant", invoice.tenant)

    if not tenant.email:
        frappe.throw(_("No email address found for Tenant: {0}").format(tenant.name))

    # Prepare email
    subject = f"Payment Receipt for Invoice {invoice.billing_period}"
    message = f"""
        Dear {tenant.tenant_name},<br><br>
        We have received your payment for the invoice of the period <strong>{invoice.billing_period}</strong>.<br><br>
        <strong>Payment Details:</strong><br>
        <ul>
            <li><strong>Invoice Number:</strong> {invoice.name}</li>
            <li><strong>Payment Amount:</strong> {payment_entry.amount_paid}</li>
            <li><strong>Payment Date:</strong> {payment_entry.payment_date}</li>
            <li><strong>Payment Method:</strong> {payment_entry.mode_of_payment}</li>
        </ul><br>
        <a href="{get_url_to_form('Payment', payment_entry.name)}" target="_blank">View Payment</a><br><br>
        Thank you,<br>
        ERCS LMIS Team
    """

    # Generate PDF receipt
    html = frappe.get_print(payment_entry.doctype, payment_entry.name, print_format="Payment Voucher")
    pdf_content = get_pdf(html)
    attachment = {
        "fname": f"Payment_Receipt_{payment_entry.name}.pdf",
        "fcontent": pdf_content
    }

    # Send email
    try:
        frappe.sendmail(
            recipients=[tenant.email],
            subject=subject,
            message=message,
            reference_doctype="Payment",
            reference_name=payment_entry.name,
            attachments=[attachment]
        )

        # Update flag
        # frappe.db.set_value("Payment", payment_entry.name, "email_sent", 1)
        frappe.msgprint(_("Payment receipt successfully sent to {0}").format(tenant.email))

    except Exception as e:
        frappe.log_error(frappe.get_traceback(), _("Email Failed for Payment {0}").format(payment_entry.name))
        frappe.throw(_("Failed to send payment receipt email: {0}").format(str(e)))

