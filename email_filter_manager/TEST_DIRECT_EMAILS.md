# Prueba de Filtros para Emails Directos

## Problema Original

El módulo `sale_delivery_authorization` enviaba emails directamente usando:

```python
mail = self.env['mail.mail'].create({...})
mail.send()
```

Esto bypasseaba completamente el sistema de filtros de `email_filter_manager` porque:
- Los filtros interceptaban `_notify_thread_by_email()` del modelo `mail.thread`
- Los emails creados directamente con `mail.mail` NO pasan por ese método
- Por lo tanto, los filtros nunca se aplicaban

## Solución Implementada

Se creó un heredero del modelo `mail.mail` que intercepta:

1. **`create()`**: Al crear el email directamente
   - Extrae los destinatarios del campo `email_to`
   - Busca el usuario asociado a cada email
   - Aplica los filtros del usuario (`should_receive_email()`)
   - Filtra los destinatarios que no deben recibir el email
   - Si no quedan destinatarios, retorna un objeto vacío (sin crear el email)

2. **`send()`**: Al enviar el email (segunda capa de protección)
   - Similar al create, pero actúa cuando ya existe el registro
   - Útil para emails creados previamente que se envían después
   - Marca como 'sent' los emails sin destinatarios para evitar reintentos

## Cómo Probar

### 1. Configurar filtros de prueba

En Odoo:
1. Ir a tu usuario → Preferencias
2. Habilitar "Filtros de Email Activos"
3. En la pestaña "Email Filters":
   - Agregar "sale.order" a los Modelos Bloqueados
   - O crear un filtro de contenido que bloquee "Autorización"

### 2. Probar con sale_delivery_authorization

1. Crear y confirmar una orden de venta
2. Verificar que NO llegue el email de "Solicitud de Autorización"
3. Revisar los logs del servidor:
   ```
   [Email Filter Manager] Blocked direct email for user 'Usuario' ...
   ```

### 3. Probar con código Python

En la shell de Odoo:

```python
# Crear un email directo de prueba
mail = env['mail.mail'].create({
    'subject': 'Prueba de filtro directo',
    'body_html': '<p>Este email debería ser filtrado</p>',
    'email_from': 'sistema@ejemplo.com',
    'email_to': 'usuario@ejemplo.com',  # Tu email de usuario
    'model': 'sale.order',
    'res_id': 1,
})

# Si el usuario tiene bloqueado 'sale.order', el email NO se creará
# o no tendrá destinatarios

# Verificar
print(f"Email creado: {mail.id if mail else 'NO'}")
print(f"Destinatarios: {mail.email_to if mail else 'NINGUNO'}")

# Intentar enviar
if mail:
    mail.send()
    # Verificar estado
    print(f"Estado: {mail.state}")
```

### 4. Verificar logs

Los logs mostrarán:
```
[Email Filter Manager] Blocked direct email for user 'Juan Perez' (juan@ejemplo.com):
Subject='Solicitud de Autorización - Orden SO001', Model=sale.order
```

## Ventajas de Esta Solución

1. **No requiere modificar otros módulos**: `sale_delivery_authorization` sigue funcionando igual
2. **Protección global**: Intercepta TODOS los emails directos del sistema
3. **Doble capa**: Actúa en `create()` y `send()` para máxima efectividad
4. **Transparente**: Si no hay filtros activos, funciona como siempre
5. **Reutilizable**: Beneficia a cualquier módulo que use `mail.mail` directo

## Notas Técnicas

### Context flag para deshabilitar

Si algún email crítico necesita bypassear los filtros:

```python
mail = env['mail.mail'].with_context(email_filter_disabled=True).create({...})
```

### Emails múltiples

El código soporta múltiples destinatarios separados por coma en `email_to`:
- Evalúa cada destinatario individualmente
- Solo envía a los que deben recibir según sus filtros

### Compatibilidad

- Compatible con Odoo 16
- No rompe funcionalidad existente
- Los usuarios sin filtros activos no se ven afectados
