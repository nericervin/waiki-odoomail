# -*- coding: utf-8 -*-

from odoo import models, fields, api


class MailMessage(models.Model):
    _inherit = 'mail.channel'

    def get_active_channel(self, message, type):
        message_list = []
        for record in self:
            if type == 'content':
                messages = self.env['mail.message'].search([('id','in', record.message_ids.ids), ('body','ilike', message)])
                message_list = messages.ids
            if type == 'subject':
                messages = self.env['mail.message'].search([('id','in', record.message_ids.ids), ('subject','ilike', message)])
                message_list = messages.ids
            if type == 'author':
                messages = self.env['mail.message'].search([('id','in', record.message_ids.ids), ('author_id.name','ilike', message)])
                message_list = messages.ids
        return message_list
            
