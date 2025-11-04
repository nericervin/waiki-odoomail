# Ejemplos de Uso Seguro

## 🎯 Casos de Uso Típicos y Seguros

---

## Caso 1: Usuario Sobrecargado de Notificaciones

### Problema
Juan, gerente de ventas, recibe 100+ emails diarios de Odoo sobre pedidos de venta y no puede concentrarse en emails importantes.

### Solución Segura

```python
# Juan configura filtros SOLO para él
juan = env['res.users'].search([('login', '=', 'juan@empresa.com')])

# Paso 1: Activar filtros
juan.email_filter_enabled = True

# Paso 2: Bloquear emails del modelo sale.order
sale_model = env['ir.model'].search([('model', '=', 'sale.order')])
juan.email_blocked_models = [(6, 0, [sale_model.id])]

# Paso 3: Mantener acción por defecto en 'allow'
juan.email_default_action = 'allow'  # Ya es el default

# RESULTADO:
# - Juan NO recibe emails de pedidos de venta
# - Juan SÍ recibe emails de otros modelos (facturas, proyectos, etc.)
# - Otros usuarios NO afectados
# - Juan ve notificaciones inbox normalmente
# - Clientes y proveedores NO afectados
```

### Reversión Rápida

```python
# Si Juan necesita emails de pedidos temporalmente
juan.email_filter_enabled = False

# O eliminar el filtro específico
juan.email_blocked_models = [(5, 0, 0)]
```

---

## Caso 2: Equipo Completo con Horario Laboral

### Problema
El equipo de soporte NO quiere recibir emails fuera del horario laboral (9am - 6pm, Lunes-Viernes).

### Solución Segura

```python
# Crear filtro horario para cada usuario del equipo
soporte_users = env['res.users'].search([
    ('groups_id', 'in', [ref('soporte.group_soporte')])
])

for user in soporte_users:
    # Activar filtros
    user.email_filter_enabled = True

    # Crear rango horario: PERMITIR solo 9am-6pm L-V
    env['email.time.range'].create({
        'name': 'Horario Laboral',
        'user_id': user.id,
        'start_time': 9.0,      # 9:00 AM
        'end_time': 18.0,       # 6:00 PM
        'monday': True,
        'tuesday': True,
        'wednesday': True,
        'thursday': True,
        'friday': True,
        'saturday': False,
        'sunday': False,
        'action': 'allow',       # PERMITIR en este horario
        'timezone': 'America/Argentina/Buenos_Aires',
    })

    # Mantener default='allow' para otros casos
    user.email_default_action = 'allow'

# RESULTADO:
# - Equipo recibe emails 9am-6pm L-V
# - Fuera de horario: NO reciben emails
# - Otros equipos NO afectados
# - Clientes externos NO afectados
# - Urgencias pueden usar contexto bypass (ver abajo)
```

### Bypass para Urgencias

```python
# Administrador puede enviar email urgente fuera de horario
record.with_context(email_filter_disabled=True).message_post(
    body='URGENTE: Problema crítico en producción',
    partner_ids=soporte_users.mapped('partner_id').ids,
)
# Este email IGNORARÁ los filtros horarios
```

---

## Caso 3: Filtrar por Palabras Clave

### Problema
María quiere bloquear emails con "SPAM" en el asunto pero recibir todo lo demás.

### Solución Segura

```python
maria = env['res.users'].search([('login', '=', 'maria@empresa.com')])

# Activar filtros
maria.email_filter_enabled = True

# Crear filtro de contenido
env['email.content.filter'].create({
    'name': 'Bloquear SPAM',
    'user_id': maria.id,
    'filter_type': 'subject',
    'filter_text': 'SPAM',
    'action': 'block',
    'case_sensitive': False,
    'use_regex': False,
})

# IMPORTANTE: Mantener default='allow'
maria.email_default_action = 'allow'

# RESULTADO:
# - Emails con "SPAM" en asunto → Bloqueados
# - Emails con "spam" en asunto → Bloqueados (case insensitive)
# - Todos los demás emails → Recibidos normalmente
# - Otros usuarios NO afectados
```

### Versión Avanzada con Regex

```python
# Bloquear emails con patrones como [AD], [SPAM], [PROMOCIÓN]
env['email.content.filter'].create({
    'name': 'Bloquear Tags Publicitarios',
    'user_id': maria.id,
    'filter_type': 'subject',
    'filter_text': r'\[(AD|SPAM|PROMOCIÓN|PUBLICIDAD)\]',
    'action': 'block',
    'use_regex': True,
})
```

---

## Caso 4: Permitir Solo Emails Importantes

### Problema
Director ejecutivo solo quiere emails de temas críticos (facturas, contratos).

### Solución Segura (Enfoque Lista Blanca)

```python
ceo = env['res.users'].search([('login', '=', 'ceo@empresa.com')])

# Activar filtros
ceo.email_filter_enabled = True

# CLAVE: Cambiar a 'block' por defecto
ceo.email_default_action = 'block'  # Bloquea todo por defecto

# Crear filtros ALLOW para temas importantes
# Permitir emails con "URGENTE" en asunto
env['email.content.filter'].create({
    'name': 'Permitir Urgentes',
    'user_id': ceo.id,
    'filter_type': 'subject',
    'filter_text': 'URGENTE',
    'action': 'allow',  # ← PERMITIR
})

# Permitir emails con "Contrato" en asunto
env['email.content.filter'].create({
    'name': 'Permitir Contratos',
    'user_id': ceo.id,
    'filter_type': 'subject',
    'filter_text': 'Contrato',
    'action': 'allow',
})

# Permitir emails del modelo account.move (facturas)
invoice_model = env['ir.model'].search([('model', '=', 'account.move')])
# Nota: Para lista blanca, usar filtros de contenido o custom

# RESULTADO:
# - Solo recibe emails que coincidan con filtros 'allow'
# - Todo lo demás bloqueado
# - Notificaciones inbox siguen funcionando
# - Puede ajustar lista fácilmente
```

**⚠️ ADVERTENCIA**: Este enfoque es agresivo. Usar solo para usuarios que realmente lo necesitan.

---

## Caso 5: Copiar Configuración entre Usuarios

### Problema
El equipo de ventas quiere usar los mismos filtros de su líder.

### Solución Segura

```python
# Usar wizard de copia
lider_ventas = env['res.users'].search([('login', '=', 'lider@empresa.com')])
equipo_ventas = env['res.users'].search([
    ('groups_id', 'in', [ref('sales_team.group_sale_salesman')])
])

# Opción A: Desde interfaz web
# 1. Ir a usuario líder
# 2. Click en "Copiar Filtros Hacia Otros Usuarios"
# 3. Seleccionar equipo
# 4. Confirmar

# Opción B: Programáticamente
wizard = env['copy.filters.to.wizard'].create({
    'source_user_id': lider_ventas.id,
    'target_user_ids': [(6, 0, equipo_ventas.ids)],
})
wizard.action_copy_filters()

# RESULTADO:
# - Todo el equipo tiene mismos filtros
# - Cada usuario puede ajustar individualmente después
# - Administración centralizada fácil
```

---

## Caso 6: Testing Sin Afectar Producción

### Problema
Quiero probar filtros antes de aplicarlos realmente.

### Solución Segura

```python
# Usar método de test (NO envía emails reales)
user = env['res.users'].browse(USER_ID)

# Configurar filtros en el usuario
user.email_filter_enabled = True
# ... configurar filtros ...

# Probar con datos simulados
resultado = env['mail.thread'].test_email_filters(
    user.id,
    {
        'model': 'sale.order',
        'subject': 'Pedido de Prueba #SO001',
        'body': 'Contenido del email...',
        'subtype_id': subtipo_id,
        'sender': 'cliente@example.com',
    }
)

print("¿Usuario recibirá el email?", resultado['should_receive'])
print("Filtros activos:", resultado['filters_enabled'])
print("Evaluación detallada:", resultado['evaluation_details'])

# RESULTADO:
# - Sabes si el filtro funcionará
# - NO se envían emails reales
# - Puedes ajustar antes de activar
```

---

## ⚠️ Prácticas a EVITAR

### ❌ MAL: Bloquear todo sin pensarlo

```python
# NO HACER ESTO
user.email_filter_enabled = True
user.email_default_action = 'block'  # Sin filtros 'allow'
# Resultado: Usuario NO recibe NINGÚN email
```

### ❌ MAL: Aplicar filtros a partners sin usuario

```python
# NO NECESARIO - Ya están protegidos automáticamente
# El código verifica si hay usuario antes de aplicar filtros
```

### ❌ MAL: Configurar filtros para usuarios sin preguntarles

```python
# NO HACER ESTO sin autorización
# Cada usuario debe controlar sus propios filtros
# Excepción: Administrador con razón válida
```

---

## ✅ Mejores Prácticas

### 1. Empezar Simple

```python
# Paso 1: Activar solo para TI
user.email_filter_enabled = True

# Paso 2: Bloquear UN modelo problemático
user.email_blocked_models = [(6, 0, [modelo_id])]

# Paso 3: Monitorear logs
user.email_log_blocked = True

# Paso 4: Ajustar según necesidad
```

### 2. Documentar Filtros

```python
# Usar campo 'notes' en filtros
env['email.content.filter'].create({
    'name': 'Bloquear Alertas Sistema',
    'notes': """
        Bloqueamos emails automáticos del sistema de monitoreo
        porque ya tenemos alertas por SMS.
        Configurado: 2024-01-15
        Por: Admin
    """,
    # ... resto de campos
})
```

### 3. Revisar Periódicamente

```python
# Script para auditar filtros activos
users_with_filters = env['res.users'].search([
    ('email_filter_enabled', '=', True)
])

for user in users_with_filters:
    print(f"\n{user.name}:")
    print(f"  Modelos bloqueados: {len(user.email_blocked_models)}")
    print(f"  Filtros contenido: {len(user.email_content_filters)}")
    print(f"  Rangos horarios: {len(user.email_time_ranges)}")
    print(f"  Default: {user.email_default_action}")
```

### 4. Tener Plan de Reversión

```python
# Función para deshabilitar todos los filtros (emergencia)
def deshabilitar_todos_filtros():
    users = env['res.users'].search([('email_filter_enabled', '=', True)])
    users.write({'email_filter_enabled': False})
    print(f"Filtros deshabilitados para {len(users)} usuarios")
```

---

## 🎯 Conclusión

**El módulo es seguro cuando se usa con sentido común:**

1. ✅ Empezar con filtros simples
2. ✅ Probar con `test_email_filters()` primero
3. ✅ Mantener `default='allow'` a menos que sepas lo que haces
4. ✅ Usar logging para monitorear
5. ✅ Revisar filtros periódicamente
6. ✅ Tener plan de reversión

**El módulo NO es seguro si:**

1. ❌ Configuras `default='block'` sin filtros 'allow'
2. ❌ No pruebas antes de aplicar en producción
3. ❌ Configuras filtros para otros sin su conocimiento
4. ❌ No documentas qué hace cada filtro

---

## 📞 Soporte

Si tenés dudas sobre cómo configurar filtros de forma segura:

**Waiki Consultores en Sistemas**
- Email: soporte@waiki.com.ar
- Sitio web: https://www.waiki.com.ar
