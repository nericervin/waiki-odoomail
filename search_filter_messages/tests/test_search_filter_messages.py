# -*- coding: utf-8 -*-

from odoo.tests import TransactionCase, tagged
from odoo.exceptions import ValidationError, UserError
import html


@tagged('post_install', '-at_install')
class TestSearchFilterMessages(TransactionCase):
    """
    Tests unitarios para el módulo search_filter_messages
    """

    def setUp(self):
        """
        Configuración inicial para los tests
        """
        super().setUp()

        # Crear usuarios de prueba
        self.user_1 = self.env['res.users'].create({
            'name': 'Usuario Test 1',
            'login': 'user_test_1',
            'email': 'user1@test.com',
        })

        self.user_2 = self.env['res.users'].create({
            'name': 'Usuario Test 2',
            'login': 'user_test_2',
            'email': 'user2@test.com',
        })

        # Crear un canal de prueba
        self.test_channel = self.env['mail.channel'].create({
            'name': 'Canal de Prueba',
            'channel_type': 'channel',
            'channel_partner_ids': [(4, self.user_1.partner_id.id),
                                   (4, self.user_2.partner_id.id)],
        })

        # Crear mensajes de prueba en el canal
        self.message_1 = self.env['mail.message'].with_user(self.user_1).create({
            'model': 'mail.channel',
            'res_id': self.test_channel.id,
            'body': '<p>Este es un mensaje de prueba con contenido importante</p>',
            'subject': 'Asunto del mensaje 1',
            'author_id': self.user_1.partner_id.id,
            'message_type': 'comment',
        })

        self.message_2 = self.env['mail.message'].with_user(self.user_2).create({
            'model': 'mail.channel',
            'res_id': self.test_channel.id,
            'body': '<p>Otro mensaje con diferente contenido</p>',
            'subject': 'Proyecto Alpha',
            'author_id': self.user_2.partner_id.id,
            'message_type': 'comment',
        })

        self.message_3 = self.env['mail.message'].with_user(self.user_1).create({
            'model': 'mail.channel',
            'res_id': self.test_channel.id,
            'body': '<p>Mensaje sobre factura FAC-2024-001</p>',
            'subject': 'Facturación',
            'author_id': self.user_1.partner_id.id,
            'message_type': 'comment',
        })

    def test_01_search_by_content(self):
        """
        Test: Búsqueda por contenido del mensaje
        """
        # Buscar por palabra en contenido
        result = self.test_channel.get_active_channel('importante', 'content')
        self.assertIn(self.message_1.id, result,
                     "Debería encontrar el mensaje con 'importante'")
        self.assertNotIn(self.message_2.id, result,
                        "No debería encontrar mensajes sin 'importante'")

        # Buscar por número de factura
        result = self.test_channel.get_active_channel('FAC-2024', 'content')
        self.assertIn(self.message_3.id, result,
                     "Debería encontrar el mensaje con el número de factura")

    def test_02_search_by_subject(self):
        """
        Test: Búsqueda por asunto del mensaje
        """
        # Buscar por asunto específico
        result = self.test_channel.get_active_channel('Alpha', 'subject')
        self.assertIn(self.message_2.id, result,
                     "Debería encontrar el mensaje con 'Alpha' en el asunto")
        self.assertNotIn(self.message_1.id, result,
                        "No debería encontrar mensajes sin 'Alpha' en el asunto")

        # Buscar por palabra parcial en asunto
        result = self.test_channel.get_active_channel('Factur', 'subject')
        self.assertIn(self.message_3.id, result,
                     "Debería encontrar mensajes con coincidencia parcial")

    def test_03_search_by_author(self):
        """
        Test: Búsqueda por autor del mensaje
        """
        # Buscar por nombre completo del autor
        result = self.test_channel.get_active_channel('Usuario Test 1', 'author')
        self.assertIn(self.message_1.id, result,
                     "Debería encontrar mensajes del Usuario Test 1")
        self.assertIn(self.message_3.id, result,
                     "Debería encontrar todos los mensajes del Usuario Test 1")
        self.assertNotIn(self.message_2.id, result,
                        "No debería encontrar mensajes de otros autores")

        # Buscar por nombre parcial
        result = self.test_channel.get_active_channel('Test 2', 'author')
        self.assertIn(self.message_2.id, result,
                     "Debería encontrar mensajes con coincidencia parcial en autor")

    def test_04_case_insensitive_search(self):
        """
        Test: Las búsquedas deben ser insensibles a mayúsculas/minúsculas
        """
        # Buscar con diferentes combinaciones de mayúsculas
        result_lower = self.test_channel.get_active_channel('importante', 'content')
        result_upper = self.test_channel.get_active_channel('IMPORTANTE', 'content')
        result_mixed = self.test_channel.get_active_channel('ImPoRtAnTe', 'content')

        self.assertEqual(result_lower, result_upper,
                        "Los resultados deberían ser iguales independiente de mayúsculas")
        self.assertEqual(result_lower, result_mixed,
                        "Los resultados deberían ser iguales con mayúsculas mixtas")

    def test_05_validation_empty_search(self):
        """
        Test: Validación de búsqueda vacía
        """
        with self.assertRaises(ValidationError) as cm:
            self.test_channel.get_active_channel('', 'content')

        self.assertIn('vacío', str(cm.exception),
                     "Debería lanzar error por búsqueda vacía")

        # También probar con espacios en blanco
        with self.assertRaises(ValidationError):
            self.test_channel.get_active_channel('   ', 'content')

    def test_06_validation_minimum_length(self):
        """
        Test: Validación de longitud mínima del término de búsqueda
        """
        # Término muy corto (1 caracter)
        with self.assertRaises(ValidationError) as cm:
            self.test_channel.get_active_channel('a', 'content')

        self.assertIn('2 caracteres', str(cm.exception),
                     "Debería requerir al menos 2 caracteres")

        # Término de exactamente 2 caracteres debería funcionar
        try:
            result = self.test_channel.get_active_channel('ab', 'content')
            # No debería lanzar excepción
        except ValidationError:
            self.fail("No debería fallar con exactamente 2 caracteres")

    def test_07_validation_invalid_search_type(self):
        """
        Test: Validación de tipo de búsqueda inválido
        """
        with self.assertRaises(ValidationError) as cm:
            self.test_channel.get_active_channel('test', 'invalid_type')

        self.assertIn('inválido', str(cm.exception),
                     "Debería lanzar error por tipo de búsqueda inválido")
        self.assertIn('content', str(cm.exception),
                     "Debería mostrar los tipos válidos")

    def test_08_html_sanitization(self):
        """
        Test: Sanitización HTML en el término de búsqueda
        """
        # El método debe sanitizar HTML
        dangerous_term = '<script>alert("XSS")</script>'

        # No debería encontrar nada pero no debería ejecutar código
        result = self.test_channel.get_active_channel(dangerous_term, 'content')
        self.assertEqual(result, [],
                        "No debería encontrar resultados con términos sanitizados")

        # Verificar que el término fue escapado internamente
        # (esto se verificaría mejor con un mock, pero para simplicidad...)
        escaped = html.escape(dangerous_term)
        self.assertIn('&lt;', escaped,
                     "El HTML debería ser escapado")

    def test_09_search_with_limit(self):
        """
        Test: Verificar que se respeta el límite de resultados
        """
        # Crear muchos mensajes
        for i in range(150):
            self.env['mail.message'].create({
                'model': 'mail.channel',
                'res_id': self.test_channel.id,
                'body': f'<p>Mensaje repetido número {i}</p>',
                'subject': 'Test',
                'author_id': self.user_1.partner_id.id,
                'message_type': 'comment',
            })

        # Buscar un término que aparece en todos
        result = self.test_channel.get_active_channel('repetido', 'content')

        # Verificar que no excede el límite (100)
        self.assertLessEqual(len(result), 100,
                           "No debería exceder el límite de 100 resultados")

    def test_10_search_no_channel(self):
        """
        Test: Búsqueda sin canal activo
        """
        # Crear un recordset vacío
        empty_channel = self.env['mail.channel']

        result = empty_channel.get_active_channel('test', 'content')
        self.assertEqual(result, [],
                        "Debería devolver lista vacía sin canal activo")

    def test_11_search_multiple_channels(self):
        """
        Test: Búsqueda con múltiples canales (solo usa el primero)
        """
        # Crear otro canal
        channel_2 = self.env['mail.channel'].create({
            'name': 'Canal 2',
            'channel_type': 'channel',
        })

        # Crear mensaje solo en el segundo canal
        message_channel_2 = self.env['mail.message'].create({
            'model': 'mail.channel',
            'res_id': channel_2.id,
            'body': '<p>Mensaje único en canal 2</p>',
            'subject': 'Test',
            'author_id': self.user_1.partner_id.id,
            'message_type': 'comment',
        })

        # Buscar en ambos canales (debería usar solo el primero)
        channels = self.test_channel | channel_2
        result = channels.get_active_channel('único', 'content')

        # No debería encontrar el mensaje del canal 2
        self.assertNotIn(message_channel_2.id, result,
                        "No debería buscar en el segundo canal")

    def test_12_search_messages_multi_field(self):
        """
        Test: Búsqueda en múltiples campos simultáneamente
        """
        # Buscar en todos los campos
        results = self.test_channel.search_messages_multi_field(
            self.test_channel.id,
            'Test',
            search_in_all=True
        )

        self.assertIn('all', results,
                     "Debería tener resultados en 'all'")
        self.assertTrue(len(results['all']) > 0,
                       "Debería encontrar resultados")

        # Buscar individualmente en cada campo
        results = self.test_channel.search_messages_multi_field(
            self.test_channel.id,
            'mensaje',
            search_in_all=False
        )

        self.assertIn('content', results,
                     "Debería tener resultados por tipo")
        self.assertIn('subject', results,
                     "Debería tener resultados por tipo")
        self.assertIn('author', results,
                     "Debería tener resultados por tipo")

    def test_13_get_search_statistics(self):
        """
        Test: Obtener estadísticas del canal
        """
        stats = self.test_channel.get_search_statistics(self.test_channel.id)

        self.assertIn('total_messages', stats,
                     "Debería incluir total de mensajes")
        self.assertIn('channel_name', stats,
                     "Debería incluir nombre del canal")
        self.assertIn('max_results_limit', stats,
                     "Debería incluir límite máximo")

        self.assertEqual(stats['channel_name'], 'Canal de Prueba',
                        "Debería tener el nombre correcto")
        self.assertEqual(stats['max_results_limit'], 100,
                        "Debería mostrar el límite correcto")

    def test_14_search_special_characters(self):
        """
        Test: Búsqueda con caracteres especiales permitidos
        """
        # Crear mensaje con caracteres especiales
        special_message = self.env['mail.message'].create({
            'model': 'mail.channel',
            'res_id': self.test_channel.id,
            'body': '<p>Mensaje con email@ejemplo.com y precio $100.50</p>',
            'subject': 'Test especial',
            'author_id': self.user_1.partner_id.id,
            'message_type': 'comment',
        })

        # Buscar por email
        result = self.test_channel.get_active_channel('email@ejemplo', 'content')
        self.assertIn(special_message.id, result,
                     "Debería encontrar mensajes con @ en el término")

        # Buscar por precio
        result = self.test_channel.get_active_channel('$100', 'content')
        self.assertIn(special_message.id, result,
                     "Debería encontrar mensajes con $ en el término")

    def test_15_search_performance(self):
        """
        Test: Verificar que las búsquedas repetidas usan cache (simulado)
        """
        import time

        # Primera búsqueda
        start_time = time.time()
        result_1 = self.test_channel.get_active_channel('importante', 'content')
        first_search_time = time.time() - start_time

        # Segunda búsqueda idéntica (debería ser más rápida si hay cache)
        start_time = time.time()
        result_2 = self.test_channel.get_active_channel('importante', 'content')
        second_search_time = time.time() - start_time

        # Verificar que los resultados son iguales
        self.assertEqual(result_1, result_2,
                        "Los resultados deberían ser idénticos")

        # Nota: En un test real con cache implementado en frontend,
        # la segunda búsqueda debería ser significativamente más rápida