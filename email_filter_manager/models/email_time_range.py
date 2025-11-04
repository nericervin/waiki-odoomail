# -*- coding: utf-8 -*-

from odoo import models, fields, api
from datetime import datetime, time


class EmailTimeRange(models.Model):
    _name = 'email.time.range'
    _description = 'Rango Horario para Filtros de Email'
    _order = 'user_id, name'

    name = fields.Char(
        string='Nombre del Rango',
        required=True,
        help='Nombre descriptivo para identificar el rango horario'
    )
    
    user_id = fields.Many2one(
        'res.users',
        string='Usuario',
        required=True,
        default=lambda self: self.env.user,
        help='Usuario al que pertenece este rango horario'
    )
    
    start_time = fields.Float(
        string='Hora de Inicio',
        required=True,
        help='Hora de inicio del rango (formato 24h, ej: 9.5 = 9:30)'
    )
    
    end_time = fields.Float(
        string='Hora de Fin',
        required=True,
        help='Hora de fin del rango (formato 24h, ej: 17.5 = 17:30)'
    )
    
    monday = fields.Boolean(string='Lunes', default=True)
    tuesday = fields.Boolean(string='Martes', default=True)
    wednesday = fields.Boolean(string='Miércoles', default=True)
    thursday = fields.Boolean(string='Jueves', default=True)
    friday = fields.Boolean(string='Viernes', default=True)
    saturday = fields.Boolean(string='Sábado', default=False)
    sunday = fields.Boolean(string='Domingo', default=False)
    
    action = fields.Selection([
        ('allow', 'Permitir solo en este horario'),
        ('block', 'Bloquear en este horario')
    ], string='Acción', required=True, default='allow',
       help='Acción a tomar durante este rango horario')
    
    active = fields.Boolean(
        string='Activo',
        default=True,
        help='Si está marcado, el rango horario está activo'
    )
    
    timezone = fields.Selection(
        '_get_timezone_list',
        string='Zona Horaria',
        default=lambda self: self.env.user.tz or 'UTC',
        help='Zona horaria para interpretar los horarios'
    )
    
    notes = fields.Text(
        string='Notas',
        help='Notas adicionales sobre este rango horario'
    )

    def _get_timezone_list(self):
        """Obtener lista de zonas horarias"""
        import pytz
        return [(tz, tz) for tz in pytz.all_timezones]

    @api.constrains('start_time', 'end_time')
    def _check_time_range(self):
        """Validar que el rango horario sea válido"""
        for record in self:
            if not (0 <= record.start_time < 24) or not (0 <= record.end_time < 24):
                raise ValueError("Las horas deben estar entre 0 y 24")
            
            if record.start_time >= record.end_time:
                raise ValueError("La hora de inicio debe ser menor que la hora de fin")

    @api.constrains('monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday')
    def _check_at_least_one_day(self):
        """Validar que al menos un día esté seleccionado"""
        for record in self:
            days = [record.monday, record.tuesday, record.wednesday, 
                   record.thursday, record.friday, record.saturday, record.sunday]
            if not any(days):
                raise ValueError("Debe seleccionar al menos un día de la semana")

    def _float_to_time(self, float_time):
        """Convertir tiempo float a objeto time"""
        hours = int(float_time)
        minutes = int((float_time - hours) * 60)
        return time(hours, minutes)

    def _get_current_weekday(self):
        """Obtener día actual de la semana (0=lunes, 6=domingo)"""
        return datetime.now().weekday()

    def _is_day_active(self, weekday):
        """Verificar si un día específico está activo"""
        day_fields = ['monday', 'tuesday', 'wednesday', 'thursday', 
                     'friday', 'saturday', 'sunday']
        return getattr(self, day_fields[weekday])

    def is_time_in_range(self, check_datetime=None):
        """
        Verificar si la hora actual (o especificada) está en el rango
        
        Args:
            check_datetime (datetime): Fecha/hora a verificar (por defecto: ahora)
            
        Returns:
            bool: True si está en rango, False si no
        """
        self.ensure_one()
        
        if not self.active:
            return False
            
        if check_datetime is None:
            check_datetime = datetime.now()
        
        # Verificar día de la semana
        weekday = check_datetime.weekday()
        if not self._is_day_active(weekday):
            return False
        
        # Convertir hora actual a float
        current_hour = check_datetime.hour + check_datetime.minute / 60.0
        
        # Verificar si está en el rango horario
        return self.start_time <= current_hour <= self.end_time

    def should_allow_email(self, check_datetime=None):
        """
        Determinar si se debe permitir el email según este rango
        
        Args:
            check_datetime (datetime): Fecha/hora a verificar
            
        Returns:
            bool: True si se debe permitir, False si se debe bloquear
        """
        self.ensure_one()
        
        is_in_range = self.is_time_in_range(check_datetime)
        
        if self.action == 'allow':
            # Permitir solo durante el rango
            return is_in_range
        else:
            # Bloquear durante el rango
            return not is_in_range