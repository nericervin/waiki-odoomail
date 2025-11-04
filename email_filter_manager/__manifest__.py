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
    'name': 'Email Filter Manager',
    'version': '16.0.1.2.0',
    'category': 'Mail',
    'summary': 'Gestor avanzado de filtros de email por usuario',
    'description': """
Email Filter Manager
====================

Módulo para gestión avanzada de filtros de email por usuario, permitiendo:

* Filtros por modelo de Odoo
* Filtros por subtipo de mensaje
* Filtros por contenido personalizado
* Filtros por rango horario
* Configuración individual por usuario
* Interceptación inteligente de emails

Características:
* Configuración personal de filtros
* Múltiples tipos de filtrado
* Interfaz intuitiva
* Compatible con sistema de mail de Odoo
    """,
    'author': 'Waiki Consultores en Sistemas',
    'website': 'https://www.waiki.com.ar',
    'license': 'Other proprietary',
    'depends': [
        'base',
        'mail',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/copy_filters_wizard_views.xml',
        'views/res_users_views.xml',
        'views/email_filter_views.xml',
        'data/demo_data.xml',
    ],
    'installable': True,
    'auto_install': False,
    'application': False,
}