# -*- coding: utf-8 -*-

from odoo import models, fields, api


class EmailContentFilter(models.Model):
    _name = 'email.content.filter'
    _description = 'Filtro de Contenido de Email'
    _order = 'user_id, name'

    name = fields.Char(
        string='Nombre del Filtro',
        required=True,
        help='Nombre descriptivo para identificar el filtro'
    )
    
    user_id = fields.Many2one(
        'res.users',
        string='Usuario',
        required=True,
        default=lambda self: self.env.user,
        help='Usuario al que pertenece este filtro'
    )
    
    filter_type = fields.Selection([
        ('subject', 'Asunto'),
        ('body', 'Contenido'),
        ('sender', 'Remitente'),
        ('both', 'Asunto y Contenido')
    ], string='Tipo de Filtro', required=True, default='subject',
       help='Tipo de contenido a filtrar')
    
    filter_text = fields.Char(
        string='Texto a Filtrar',
        required=True,
        help='Texto que activará el filtro (no distingue mayúsculas/minúsculas)'
    )
    
    action = fields.Selection([
        ('block', 'Bloquear'),
        ('allow', 'Permitir')
    ], string='Acción', required=True, default='block',
       help='Acción a tomar cuando se encuentra el texto')
    
    active = fields.Boolean(
        string='Activo',
        default=True,
        help='Si está marcado, el filtro está activo'
    )
    
    case_sensitive = fields.Boolean(
        string='Sensible a Mayúsculas',
        default=False,
        help='Si está marcado, distingue entre mayúsculas y minúsculas'
    )
    
    use_regex = fields.Boolean(
        string='Usar Expresión Regular',
        default=False,
        help='Si está marcado, el texto se tratará como expresión regular'
    )
    
    notes = fields.Text(
        string='Notas',
        help='Notas adicionales sobre este filtro'
    )

    @api.constrains('filter_text')
    def _check_filter_text(self):
        """Validar que el texto del filtro no esté vacío"""
        for record in self:
            if not record.filter_text or not record.filter_text.strip():
                raise ValueError("El texto del filtro no puede estar vacío")

    def check_content_match(self, subject=None, body=None, sender=None):
        """
        Verificar si el contenido coincide con este filtro
        
        Args:
            subject (str): Asunto del email
            body (str): Contenido del email  
            sender (str): Remitente del email
            
        Returns:
            bool: True si coincide, False si no
        """
        self.ensure_one()
        
        if not self.active:
            return False
            
        content_to_check = ""
        
        # Determinar qué contenido verificar según el tipo de filtro
        if self.filter_type == 'subject' and subject:
            content_to_check = subject
        elif self.filter_type == 'body' and body:
            content_to_check = body
        elif self.filter_type == 'sender' and sender:
            content_to_check = sender
        elif self.filter_type == 'both':
            content_to_check = f"{subject or ''} {body or ''}"
        
        if not content_to_check:
            return False
            
        # Aplicar sensibilidad a mayúsculas
        search_text = self.filter_text
        if not self.case_sensitive:
            content_to_check = content_to_check.lower()
            search_text = search_text.lower()
        
        # Verificar coincidencia
        if self.use_regex:
            import re
            try:
                return bool(re.search(search_text, content_to_check))
            except re.error:
                return False
        else:
            return search_text in content_to_check