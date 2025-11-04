from odoo import models


class AccountMove(models.Model):
    _inherit = "account.move"

    def action_send_invoice_mail(self):
        move_type_field_map = {
            'entry': 'mail_entry',
            'out_invoice': 'mail_out_invoice',
            'out_refund': 'mail_out_refund',
            'in_invoice': 'mail_in_invoice',
            'in_refund': 'mail_in_refund',
            'out_receipt': 'mail_out_receipt',
            'in_receipt': 'mail_in_receipt',
        }
        
        for rec in self.filtered(
            lambda x: x.is_invoice(include_receipts=True) and x.journal_id.mail_template_id
        ):
            journal = rec.journal_id
            has_any_filter = any(getattr(journal, field, False) for field in move_type_field_map.values())
            
            if has_any_filter:
                field_name = move_type_field_map.get(rec.move_type)
                if field_name and not getattr(journal, field_name, False):
                    continue
            
            try:
                rec.message_post_with_template(
                    rec.journal_id.mail_template_id.id,
                )
            except Exception as error:
                title = "ERROR: Invoice was not sent via email"
                rec.message_post(body="<br/><br/>".join([
                    "<b>" + title + "</b>",
                    "Please check the email template associated with the invoice journal.",
                    "<code>" + str(error) + "</code>"
                ]),
                )