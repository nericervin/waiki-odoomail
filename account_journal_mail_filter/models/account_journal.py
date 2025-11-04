from odoo import models, fields


class AccountJournal(models.Model):
    _inherit = "account.journal"

    mail_entry = fields.Boolean('Send Mail: Asientos')
    mail_out_invoice = fields.Boolean('Send Mail: Facturas de clientes', default=True)
    mail_out_refund = fields.Boolean('Send Mail: Notas de creditos de clientes')
    mail_in_invoice = fields.Boolean('Send Mail: Facturas de proveedores')
    mail_in_refund = fields.Boolean('Send Mail: Notas de creditos de proveedores')
    mail_out_receipt = fields.Boolean('Send Mail: Recibos de venta')
    mail_in_receipt = fields.Boolean('Send Mail: Recibos de compra')