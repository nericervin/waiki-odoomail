# -*- coding: utf-8 -*-

from odoo import models, api
import logging

_logger = logging.getLogger(__name__)


class MailThread(models.AbstractModel):
    _inherit = 'mail.thread'

    def _notify_thread_by_email(self, message, recipients_data,
                                msg_vals=False,
                                mail_auto_delete=True,
                                model_description=False,
                                force_email_company=False,
                                force_email_lang=False,
                                resend_existing=False,
                                force_send=True,
                                send_after_commit=True,
                                **kwargs):
        """
        Interceptar notificaciones por email para aplicar filtros de usuario

        Este método se ejecuta ANTES de crear los registros mail.mail y
        ANTES de enviar los emails, permitiendo filtrar destinatarios
        de forma efectiva.
        """
        # Si los filtros están deshabilitados globalmente, usar comportamiento
        # estándar
        if self.env.context.get('email_filter_disabled'):
            return super()._notify_thread_by_email(
                message, recipients_data,
                msg_vals=msg_vals,
                mail_auto_delete=mail_auto_delete,
                model_description=model_description,
                force_email_company=force_email_company,
                force_email_lang=force_email_lang,
                resend_existing=resend_existing,
                force_send=force_send,
                send_after_commit=send_after_commit,
                **kwargs
            )

        # Preparar datos del mensaje para evaluación de filtros
        message_data = self._prepare_message_data_for_filters(
            message, msg_vals
        )

        # Filtrar destinatarios basándose en preferencias de usuario
        filtered_recipients = []
        blocked_partners = []

        for recipient in recipients_data:
            # Mantener destinatarios que no son por email (inbox, sms, etc)
            if recipient.get('notif') != 'email':
                filtered_recipients.append(recipient)
                continue

            # Obtener partner_id del destinatario
            partner_id = recipient.get('id')
            if not partner_id:
                # Si no hay partner_id, mantener por seguridad
                filtered_recipients.append(recipient)
                continue

            # Buscar usuario asociado al partner
            user = self.env['res.users'].sudo().search([
                ('partner_id', '=', partner_id)
            ], limit=1)

            if not user:
                # Si no hay usuario asociado, permitir por defecto
                filtered_recipients.append(recipient)
                continue

            # APLICAR FILTROS DEL USUARIO
            should_receive = user.should_receive_email(message_data)

            if should_receive:
                # Usuario debe recibir el email
                filtered_recipients.append(recipient)
            else:
                # Usuario tiene bloqueado este email
                blocked_partners.append({
                    'user': user,
                    'partner_id': partner_id,
                    'recipient_data': recipient
                })

                # Log individual si el usuario lo tiene habilitado
                if user.email_log_blocked:
                    self._log_blocked_email(user, message, message_data)

        # Log general de bloqueos
        if blocked_partners:
            blocked_count = len(blocked_partners)
            _logger.info(
                f"Email Filter Manager: Blocked {blocked_count} "
                f"notification(s) for message ID {message.id} "
                f"(model: {message_data.get('model')}, "
                f"subject: '{message_data.get('subject', 'N/A')[:50]}')"
            )

        # Si no quedan destinatarios de email después del filtrado,
        # retornar sin enviar nada
        email_recipients = [
            r for r in filtered_recipients if r.get('notif') == 'email'
        ]

        if not email_recipients:
            _logger.debug(
                f"Email Filter Manager: No recipients left after filtering "
                f"for message {message.id}. Email sending skipped."
            )
            return True

        # Llamar al método original con destinatarios filtrados
        return super()._notify_thread_by_email(
            message,
            filtered_recipients,  # ← CLAVE: Lista filtrada
            msg_vals=msg_vals,
            mail_auto_delete=mail_auto_delete,
            model_description=model_description,
            force_email_company=force_email_company,
            force_email_lang=force_email_lang,
            resend_existing=resend_existing,
            force_send=force_send,
            send_after_commit=send_after_commit,
            **kwargs
        )

    def _prepare_message_data_for_filters(self, message, msg_vals):
        """
        Preparar datos del mensaje para evaluación de filtros

        Args:
            message: Objeto mail.message
            msg_vals: Valores del mensaje (dict)

        Returns:
            dict: Datos preparados del mensaje
        """
        msg_vals = msg_vals or {}

        # Obtener información del modelo y registro
        model = getattr(message, 'model', None) or msg_vals.get('model')
        res_id = getattr(message, 'res_id', None) or msg_vals.get('res_id')

        # Información del mensaje
        subject = (
            getattr(message, 'subject', None) or
            msg_vals.get('subject', '')
        )
        body = getattr(message, 'body', None) or msg_vals.get('body', '')

        # Información del subtipo
        subtype_id = None
        if hasattr(message, 'subtype_id') and message.subtype_id:
            subtype_id = message.subtype_id.id
        elif msg_vals.get('subtype_id'):
            subtype_id = msg_vals.get('subtype_id')

        # Información del remitente
        sender = ''
        if hasattr(message, 'author_id') and message.author_id:
            sender = message.author_id.email or message.author_id.name or ''
        elif msg_vals.get('author_id'):
            author = self.env['res.partner'].browse(msg_vals['author_id'])
            if author.exists():
                sender = author.email or author.name or ''

        return {
            'model': model,
            'res_id': res_id,
            'subject': subject or '',
            'body': body or '',
            'subtype_id': subtype_id,
            'sender': sender,
            'message_id': message.id if hasattr(message, 'id') else None,
        }

    def _log_blocked_email(self, user, message, message_data):
        """
        Registrar email bloqueado en logs del sistema

        Args:
            user: Usuario que bloqueó el email (res.users)
            message: Mensaje bloqueado (mail.message)
            message_data: Datos del mensaje (dict)
        """
        subject = message_data.get('subject', 'N/A')
        model = message_data.get('model', 'N/A')
        sender = message_data.get('sender', 'N/A')

        log_msg = (
            f"[Email Filter Manager] Email blocked for user "
            f"'{user.name}' ({user.login}): "
            f"Subject='{subject[:100]}', Model={model}, Sender={sender}"
        )
        _logger.info(log_msg)

    @api.model
    def test_email_filters(self, user_id, message_data):
        """
        Método de prueba para verificar filtros de email sin enviar

        Args:
            user_id (int): ID del usuario a probar
            message_data (dict): Datos del mensaje de prueba con keys:
                - model: Modelo del objeto
                - subject: Asunto del email
                - body: Contenido del email
                - subtype_id: ID del subtipo (opcional)
                - sender: Remitente (opcional)

        Returns:
            dict: Resultado de la prueba con información detallada
        """
        user = self.env['res.users'].browse(user_id)

        if not user.exists():
            return {
                'error': 'Usuario no encontrado',
                'user_id': user_id
            }

        # Evaluar si el usuario debería recibir el email
        should_receive = user.should_receive_email(message_data)

        # Obtener estadísticas de filtros del usuario
        stats = user.get_email_filter_stats()

        # Información detallada de evaluación
        evaluation_details = []

        # Verificar cada tipo de filtro
        if user.email_filter_enabled:
            # Filtro por modelo
            if message_data.get('model'):
                is_blocked = user._is_model_blocked(message_data['model'])
                evaluation_details.append({
                    'filter_type': 'model',
                    'blocked': is_blocked,
                    'value': message_data['model']
                })

            # Filtro por subtipo
            if message_data.get('subtype_id'):
                is_blocked = user._is_subtype_blocked(
                    message_data['subtype_id']
                )
                evaluation_details.append({
                    'filter_type': 'subtype',
                    'blocked': is_blocked,
                    'value': message_data['subtype_id']
                })

            # Filtro por contenido
            content_result = user._check_content_filters(message_data)
            evaluation_details.append({
                'filter_type': 'content',
                'passed': content_result,
            })

            # Filtro por horario
            time_result = user._check_time_ranges()
            evaluation_details.append({
                'filter_type': 'time_range',
                'passed': time_result,
            })

        return {
            'user': user.name,
            'user_login': user.login,
            'should_receive': should_receive,
            'filters_enabled': user.email_filter_enabled,
            'default_action': user.email_default_action,
            'message_data': message_data,
            'evaluation_details': evaluation_details,
            'filter_stats': stats,
        }
