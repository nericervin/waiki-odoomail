# -*- coding: utf-8 -*-

from odoo import models, api
import logging

_logger = logging.getLogger(__name__)


class MailMail(models.Model):
    _inherit = 'mail.mail'

    @api.model
    def create(self, vals):
        """
        Interceptar la creación de emails directos para aplicar filtros

        Este método intercepta emails creados directamente vía mail.mail
        (que normalmente bypassean el sistema de filtros de _notify_thread_by_email)
        """
        # Si los filtros están deshabilitados globalmente, usar comportamiento
        # estándar
        if self.env.context.get('email_filter_disabled'):
            return super().create(vals)

        # Obtener el email de destino
        email_to = vals.get('email_to', '')

        if not email_to:
            # Si no hay destinatario, crear normalmente
            return super().create(vals)

        # Buscar el usuario por email
        # Nota: email_to puede contener múltiples emails separados por coma
        recipient_emails = [e.strip() for e in email_to.split(',') if e.strip()]

        if not recipient_emails:
            return super().create(vals)

        # Verificar cada destinatario
        filtered_emails = []

        for recipient_email in recipient_emails:
            # Buscar usuario asociado a este email
            user = self.env['res.users'].sudo().search([
                ('email', '=', recipient_email)
            ], limit=1)

            if not user:
                # Si no hay usuario asociado, permitir por defecto
                filtered_emails.append(recipient_email)
                continue

            # Preparar datos del mensaje para evaluación
            message_data = {
                'model': vals.get('model', ''),
                'res_id': vals.get('res_id', False),
                'subject': vals.get('subject', ''),
                'body': vals.get('body_html', '') or vals.get('body', ''),
                'subtype_id': False,  # Los emails directos no suelen tener subtipo
                'sender': vals.get('email_from', ''),
            }

            # Aplicar filtros del usuario
            should_receive = user.should_receive_email(message_data)

            if should_receive:
                # Usuario debe recibir el email
                filtered_emails.append(recipient_email)
            else:
                # Usuario tiene bloqueado este email
                _logger.info(
                    f"[Email Filter Manager] Blocked direct email for user "
                    f"'{user.name}' ({user.login}): "
                    f"Subject='{message_data.get('subject', 'N/A')[:100]}', "
                    f"Model={message_data.get('model', 'N/A')}"
                )

                # Log individual si el usuario lo tiene habilitado
                if user.email_log_blocked:
                    _logger.info(
                        f"[Email Filter Manager - User Log] User '{user.name}' "
                        f"blocked email: {message_data.get('subject', 'N/A')[:50]}"
                    )

        # Si no quedan destinatarios después del filtrado, no crear el email
        if not filtered_emails:
            _logger.info(
                f"[Email Filter Manager] No recipients left after filtering. "
                f"Email not created. Original subject: '{vals.get('subject', 'N/A')[:50]}'"
            )
            # Retornar un mail.mail vacío (sin crear en BD) para evitar errores
            # en el código que espera un objeto mail.mail
            return self.browse()

        # Actualizar email_to con los destinatarios filtrados
        vals['email_to'] = ', '.join(filtered_emails)

        # Crear el email con los destinatarios filtrados
        return super().create(vals)

    def send(self, auto_commit=False, raise_exception=False):
        """
        Interceptar el envío de emails para aplicar filtros de última instancia

        Este método se ejecuta cuando se llama mail.send() y es una segunda
        capa de protección por si el email ya fue creado previamente.
        """
        # Si los filtros están deshabilitados globalmente, usar comportamiento
        # estándar
        if self.env.context.get('email_filter_disabled'):
            return super().send(
                auto_commit=auto_commit,
                raise_exception=raise_exception
            )

        # Filtrar los emails que realmente deben enviarse
        emails_to_send = self.browse()

        for mail in self:
            # Si el email no tiene destinatario, cancelar
            if not mail.email_to:
                _logger.info(
                    f"[Email Filter Manager] Skipping email {mail.id} "
                    f"without recipient"
                )
                # Marcar como enviado para evitar reintentos
                mail.write({'state': 'sent'})
                continue

            # Obtener destinatarios
            recipient_emails = [
                e.strip() for e in mail.email_to.split(',') if e.strip()
            ]

            filtered_emails = []

            for recipient_email in recipient_emails:
                # Buscar usuario asociado
                user = self.env['res.users'].sudo().search([
                    ('email', '=', recipient_email)
                ], limit=1)

                if not user:
                    # Si no hay usuario, permitir
                    filtered_emails.append(recipient_email)
                    continue

                # Preparar datos del mensaje
                message_data = {
                    'model': mail.model or '',
                    'res_id': mail.res_id or False,
                    'subject': mail.subject or '',
                    'body': mail.body_html or mail.body or '',
                    'subtype_id': False,
                    'sender': mail.email_from or '',
                }

                # Verificar si debe recibir
                should_receive = user.should_receive_email(message_data)

                if should_receive:
                    filtered_emails.append(recipient_email)
                else:
                    _logger.info(
                        f"[Email Filter Manager] Blocked email {mail.id} "
                        f"for user '{user.name}' at send time"
                    )

            # Si no quedan destinatarios, marcar como enviado y skip
            if not filtered_emails:
                _logger.info(
                    f"[Email Filter Manager] No recipients left for email "
                    f"{mail.id}. Marking as sent."
                )
                mail.write({'state': 'sent'})
                continue

            # Actualizar destinatarios si cambiaron
            if set(filtered_emails) != set(recipient_emails):
                mail.write({'email_to': ', '.join(filtered_emails)})

            # Agregar a la lista de emails a enviar
            emails_to_send |= mail

        # Enviar solo los emails filtrados
        if emails_to_send:
            return super(MailMail, emails_to_send).send(
                auto_commit=auto_commit,
                raise_exception=raise_exception
            )

        return True
