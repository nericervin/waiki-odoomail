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
    'name': 'Account Journal Mail Filter',
    'version': '16.0.1.0.0',
    'category': 'Accounting',
    'summary': 'Filtro de envío de emails por tipo de movimiento en diarios contables',
    'description': """
Account Journal Mail Filter
============================

Módulo para filtrar el envío automático de emails en diarios contables según el tipo de movimiento.

Características:
* Configuración por diario de qué tipos de movimientos enviarán email
* Selección múltiple de tipos: facturas de cliente, facturas de proveedor, notas de crédito, etc.
* Compatible con templates de email configurados en el diario
* Fácil configuración desde la vista del diario
    """,
    'author': 'Waiki Consultores en Sistemas',
    'website': 'https://www.waiki.com.ar',
    'license': 'Other proprietary',
    'depends': [
        'account_ux',
    ],
    'data': [
        'views/account_journal_views.xml',
    ],
    'installable': True,
    'auto_install': False,
    'application': False,
}