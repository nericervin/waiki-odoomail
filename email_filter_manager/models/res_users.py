# -*- coding: utf-8 -*-

from odoo import models, fields, api


class ResUsers(models.Model):
    _inherit = 'res.users'

    # Campo para bloquear modelos específicos
    email_blocked_models = fields.Many2many(
        'ir.model',
        'user_blocked_models_rel',
        'user_id',
        'model_id',
        string='Modelos Bloqueados',
        help='Modelos de los cuales no desea recibir notificaciones por email'
    )
    
    # Campo para bloquear subtipos específicos
    email_blocked_subtypes = fields.Many2many(
        'mail.message.subtype',
        'user_blocked_subtypes_rel', 
        'user_id',
        'subtype_id',
        string='Subtipos Bloqueados',
        help='Subtipos de mensaje que no desea recibir por email'
    )
    
    # Campo para filtros de contenido personalizados
    email_content_filters = fields.One2many(
        'email.content.filter',
        'user_id',
        string='Filtros de Contenido',
        help='Filtros personalizados basados en contenido del email'
    )
    
    # Campo para rangos horarios
    email_time_ranges = fields.One2many(
        'email.time.range',
        'user_id', 
        string='Rangos Horarios',
        help='Rangos horarios para control de emails'
    )
    
    # Configuraciones adicionales
    email_filter_enabled = fields.Boolean(
        string='Filtros de Email Activos',
        default=False,
        help='Si está marcado, los filtros de email están activos para este usuario'
    )
    
    email_default_action = fields.Selection([
        ('allow', 'Permitir por defecto'),
        ('block', 'Bloquear por defecto')
    ], string='Acción por Defecto', default='allow',
       help='Acción a tomar cuando ningún filtro coincide')
    
    email_log_blocked = fields.Boolean(
        string='Registrar Emails Bloqueados',
        default=False,
        help='Si está marcado, se registrarán los emails que fueron bloqueados'
    )

    def should_receive_email(self, message_data):
        """
        Determinar si el usuario debe recibir un email específico
        
        Args:
            message_data (dict): Datos del mensaje con keys:
                - model: Modelo del objeto
                - res_id: ID del registro
                - subject: Asunto del email
                - body: Contenido del email
                - subtype_id: ID del subtipo
                - sender: Remitente
                
        Returns:
            bool: True si debe recibir el email, False si debe bloquearlo
        """
        self.ensure_one()
        
        # Si los filtros no están activos, permitir
        if not self.email_filter_enabled:
            return True
        
        # Verificar filtro por modelo
        if message_data.get('model') and self._is_model_blocked(message_data['model']):
            return False
        
        # Verificar filtro por subtipo
        if message_data.get('subtype_id') and self._is_subtype_blocked(message_data['subtype_id']):
            return False
        
        # Verificar filtros de contenido
        if not self._check_content_filters(message_data):
            return False
        
        # Verificar rangos horarios
        if not self._check_time_ranges():
            return False
        
        # Si llegamos aquí, aplicar acción por defecto
        return self.email_default_action == 'allow'

    def _is_model_blocked(self, model_name):
        """Verificar si un modelo está bloqueado"""
        if not model_name:
            return False
        
        blocked_model = self.email_blocked_models.filtered(
            lambda m: m.model == model_name
        )
        return bool(blocked_model)

    def _is_subtype_blocked(self, subtype_id):
        """Verificar si un subtipo está bloqueado"""
        if not subtype_id:
            return False
        
        return subtype_id in self.email_blocked_subtypes.ids

    def _check_content_filters(self, message_data):
        """
        Verificar filtros de contenido
        
        Returns:
            bool: True si debe permitir, False si debe bloquear
        """
        if not self.email_content_filters:
            return True
        
        subject = message_data.get('subject', '')
        body = message_data.get('body', '')
        sender = message_data.get('sender', '')
        
        # Primero evaluar filtros 'allow' (permitir)
        allow_filters = self.email_content_filters.filtered(lambda f: f.action == 'allow')
        for content_filter in allow_filters:
            if content_filter.check_content_match(subject, body, sender):
                return True  # Permitir inmediatamente
        
        # Luego evaluar filtros 'block' (bloquear)
        block_filters = self.email_content_filters.filtered(lambda f: f.action == 'block')
        for content_filter in block_filters:
            if content_filter.check_content_match(subject, body, sender):
                return False  # Bloquear
        
        # Si no hay coincidencias, permitir por defecto
        return True

    def _check_time_ranges(self):
        """
        Verificar rangos horarios
        
        Returns:
            bool: True si debe permitir, False si debe bloquear
        """
        if not self.email_time_ranges:
            return True
        
        # Si hay rangos horarios configurados, verificar cada uno
        for time_range in self.email_time_ranges:
            if not time_range.should_allow_email():
                return False
        
        return True

    @api.model
    def get_email_filter_stats(self):
        """
        Obtener estadísticas de filtros de email para el usuario actual
        
        Returns:
            dict: Estadísticas de filtros
        """
        user = self.env.user
        
        return {
            'filters_enabled': user.email_filter_enabled,
            'blocked_models_count': len(user.email_blocked_models),
            'blocked_subtypes_count': len(user.email_blocked_subtypes),
            'content_filters_count': len(user.email_content_filters),
            'time_ranges_count': len(user.email_time_ranges),
            'default_action': user.email_default_action,
        }

