# -*- coding: utf-8 -*-

# Custom License Agreement
# Waiki Consultores en Sistemas
#
# All rights reserved.
#
# This software and its code are the exclusive property of Waiki Consultores en Sistemas.
# By installing, using, or accessing this software, you agree to the following terms:
#
# 1. Ownership:
#    - This software, including its source code, is exclusively owned by Waiki Consultores en Sistemas.
#    - The rights provided to the customer are limited to a non-exclusive license for usage.
#
# 2. Restrictions:
#    - The customer may not copy, modify, redistribute, sublicense, sell, or transfer this software
#      without prior written approval from Waiki Consultores en Sistemas.
#    - Any attempt to decompile, reverse-engineer, or derive source code is strictly prohibited.
#
# 3. Installation:
#    - This software must be installed only under the supervision or explicit authorization
#      of Waiki Consultores en Sistemas.
#
# 4. Usage:
#    - The payment made by the customer constitutes a license fee for usage and does not transfer
#      any ownership rights.
#
# 5. Breach:
#    - Any violation of the above terms will result in the immediate revocation of the license,
#      without refund or prior notice.
#
# For full terms and conditions, please contact Waiki Consultores en Sistemas.

{
    'name': "Búsqueda y Filtrado de Mensajes | Search Filter Messages",
    'version': '16.0.1.0',
    'category': 'Extra Tools',
    'summary': 'Búsqueda avanzada y filtrado de mensajes en canales de Odoo',
    'description': """
Búsqueda y Filtrado de Mensajes
================================

Este módulo permite buscar y filtrar mensajes en los canales de chat de Odoo.

Características:
- Búsqueda por contenido
- Búsqueda por asunto
- Búsqueda por autor
- Interfaz intuitiva con dropdown
- Navegación por teclado
""",
    'author': 'Waiki Consultores en Sistemas',
    'website': 'https://www.waikiservicios.com',
    'depends': ['base', 'mail'],
    'data': [
    ],
    'assets': {
        'web.assets_backend': [
            'search_filter_messages/static/src/components/thread_view_topbar/thread_view_topbar.xml',
            'search_filter_messages/static/src/js/search.js',
        ],
        'web.assets_common': [
            'search_filter_messages/static/src/scss/style.scss',
        ]
    },
    'license': 'Other proprietary',
    'installable': True,
    'auto_install': False,
    'application': False,
}