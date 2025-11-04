# -*- coding: utf-8 -*-

from odoo import models, fields, api
from odoo.exceptions import UserError


class CopyFiltersFromWizard(models.TransientModel):
    _name = 'copy.filters.from.wizard'
    _description = 'Copiar filtros desde otro usuario'

    user_id = fields.Many2one(
        'res.users',
        string='Usuario Destino',
        required=True,
        help='Usuario al que se copiarán los filtros'
    )
    
    source_user_id = fields.Many2one(
        'res.users',
        string='Copiar filtros desde',
        required=True,
        help='Usuario desde el cual copiar los filtros'
    )

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        # Establecer el usuario actual como destino por defecto
        if self.env.context.get('active_id'):
            res['user_id'] = self.env.context['active_id']
        return res

    def action_copy_filters(self):
        """Copiar filtros desde el usuario origen al usuario destino"""
        self.ensure_one()
        
        if self.user_id.id == self.source_user_id.id:
            raise UserError('No se puede copiar filtros del mismo usuario.')
        
        # Limpiar filtros existentes del usuario destino
        self._clear_user_filters(self.user_id)
        
        # Copiar filtros del usuario origen
        self._copy_user_filters(self.source_user_id, self.user_id)
        
        # Mostrar notificación y cerrar wizard
        return {
            'type': 'ir.actions.act_window_close',
            'effect': {
                'type': 'rainbow_man',
                'message': f'Los filtros de {self.source_user_id.name} han sido copiados exitosamente a {self.user_id.name}.',
            }
        }

    def _clear_user_filters(self, user):
        """Limpiar todos los filtros de un usuario"""
        # Limpiar filtros de contenido
        user.email_content_filters.unlink()
        
        # Limpiar rangos horarios
        user.email_time_ranges.unlink()
        
        # Limpiar relaciones many2many
        user.email_blocked_models = [(5, 0, 0)]
        user.email_blocked_subtypes = [(5, 0, 0)]

    def _copy_user_filters(self, source_user, dest_user):
        """Copiar filtros de un usuario a otro"""
        # Copiar configuración básica
        dest_user.write({
            'email_filter_enabled': source_user.email_filter_enabled,
            'email_default_action': source_user.email_default_action,
            'email_log_blocked': source_user.email_log_blocked,
        })
        
        # Copiar modelos bloqueados
        dest_user.email_blocked_models = [(6, 0, source_user.email_blocked_models.ids)]
        
        # Copiar subtipos bloqueados
        dest_user.email_blocked_subtypes = [(6, 0, source_user.email_blocked_subtypes.ids)]
        
        # Copiar filtros de contenido
        for content_filter in source_user.email_content_filters:
            self.env['email.content.filter'].create({
                'name': content_filter.name,
                'user_id': dest_user.id,
                'filter_type': content_filter.filter_type,
                'filter_text': content_filter.filter_text,
                'action': content_filter.action,
                'active': content_filter.active,
                'case_sensitive': content_filter.case_sensitive,
                'use_regex': content_filter.use_regex,
                'notes': content_filter.notes,
            })
        
        # Copiar rangos horarios
        for time_range in source_user.email_time_ranges:
            self.env['email.time.range'].create({
                'name': time_range.name,
                'user_id': dest_user.id,
                'start_time': time_range.start_time,
                'end_time': time_range.end_time,
                'monday': time_range.monday,
                'tuesday': time_range.tuesday,
                'wednesday': time_range.wednesday,
                'thursday': time_range.thursday,
                'friday': time_range.friday,
                'saturday': time_range.saturday,
                'sunday': time_range.sunday,
                'action': time_range.action,
                'active': time_range.active,
                'timezone': time_range.timezone,
                'notes': time_range.notes,
            })


class CopyFiltersToWizard(models.TransientModel):
    _name = 'copy.filters.to.wizard'
    _description = 'Copiar filtros hacia múltiples usuarios'

    source_user_id = fields.Many2one(
        'res.users',
        string='Usuario Origen',
        required=True,
        help='Usuario desde el cual copiar los filtros'
    )
    
    target_user_ids = fields.Many2many(
        'res.users',
        'copy_filters_to_wizard_users_rel',
        'wizard_id',
        'user_id',
        string='Usuarios Destino',
        required=True,
        help='Usuarios a los que se copiarán los filtros'
    )

    @api.model
    def default_get(self, fields_list):
        res = super().default_get(fields_list)
        # Establecer el usuario actual como origen por defecto
        if self.env.context.get('active_id'):
            res['source_user_id'] = self.env.context['active_id']
        return res

    def action_copy_filters(self):
        """Copiar filtros desde el usuario origen hacia múltiples usuarios"""
        self.ensure_one()
        
        if self.source_user_id in self.target_user_ids:
            raise UserError('El usuario origen no puede estar en la lista de destinos.')
        
        copied_count = 0
        
        for target_user in self.target_user_ids:
            # Limpiar filtros existentes del usuario destino
            self._clear_user_filters(target_user)
            
            # Copiar filtros del usuario origen
            self._copy_user_filters(self.source_user_id, target_user)
            copied_count += 1
        
        # Mostrar notificación y cerrar wizard
        return {
            'type': 'ir.actions.act_window_close',
            'effect': {
                'type': 'rainbow_man',
                'message': f'Los filtros de {self.source_user_id.name} han sido copiados exitosamente a {copied_count} usuario(s).',
            }
        }

    def _clear_user_filters(self, user):
        """Limpiar todos los filtros de un usuario"""
        # Limpiar filtros de contenido
        user.email_content_filters.unlink()
        
        # Limpiar rangos horarios
        user.email_time_ranges.unlink()
        
        # Limpiar relaciones many2many
        user.email_blocked_models = [(5, 0, 0)]
        user.email_blocked_subtypes = [(5, 0, 0)]

    def _copy_user_filters(self, source_user, dest_user):
        """Copiar filtros de un usuario a otro"""
        # Copiar configuración básica
        dest_user.write({
            'email_filter_enabled': source_user.email_filter_enabled,
            'email_default_action': source_user.email_default_action,
            'email_log_blocked': source_user.email_log_blocked,
        })
        
        # Copiar modelos bloqueados
        dest_user.email_blocked_models = [(6, 0, source_user.email_blocked_models.ids)]
        
        # Copiar subtipos bloqueados
        dest_user.email_blocked_subtypes = [(6, 0, source_user.email_blocked_subtypes.ids)]
        
        # Copiar filtros de contenido
        for content_filter in source_user.email_content_filters:
            self.env['email.content.filter'].create({
                'name': content_filter.name,
                'user_id': dest_user.id,
                'filter_type': content_filter.filter_type,
                'filter_text': content_filter.filter_text,
                'action': content_filter.action,
                'active': content_filter.active,
                'case_sensitive': content_filter.case_sensitive,
                'use_regex': content_filter.use_regex,
                'notes': content_filter.notes,
            })
        
        # Copiar rangos horarios
        for time_range in source_user.email_time_ranges:
            self.env['email.time.range'].create({
                'name': time_range.name,
                'user_id': dest_user.id,
                'start_time': time_range.start_time,
                'end_time': time_range.end_time,
                'monday': time_range.monday,
                'tuesday': time_range.tuesday,
                'wednesday': time_range.wednesday,
                'thursday': time_range.thursday,
                'friday': time_range.friday,
                'saturday': time_range.saturday,
                'sunday': time_range.sunday,
                'action': time_range.action,
                'active': time_range.active,
                'timezone': time_range.timezone,
                'notes': time_range.notes,
            })