# Guía de Actualización - Email Filter Manager

## Actualización de 16.0.1.0.0 a 16.0.1.1.0

Esta actualización corrige un **bug crítico** que impedía el bloqueo efectivo de emails.

---

## ⚠️ IMPORTANTE

**La versión anterior (1.0.0) NO bloqueaba emails realmente.** Esta actualización corrige ese problema fundamental.

---

## 📋 Pasos de Actualización

### 1. Backup de la Base de Datos
```bash
# Desde el contenedor o servidor
pg_dump -U odoo -d nombre_db > backup_pre_upgrade_$(date +%Y%m%d).sql
```

### 2. Detener el Servidor Odoo
```bash
# Si usas systemd
sudo systemctl stop odoo

# Si usas docker compose
docker compose stop odoo
```

### 3. Actualizar el Código del Módulo

Los archivos ya están actualizados. Si necesitás revertir, hay un backup:
```bash
# El backup está en:
/opt/odooce-demos/16/customcode/waikiservicios/waiki-odoomail/email_filter_manager/models/mail_thread.py.backup
```

### 4. Reiniciar el Servidor Odoo
```bash
# Si usas systemd
sudo systemctl start odoo

# Si usas docker compose
docker compose up -d odoo
```

### 5. Actualizar el Módulo en Odoo

**Opción A - Desde la Interfaz Web:**
1. Ir a `Apps`
2. Buscar "Email Filter Manager"
3. Click en el menú de 3 puntos → `Actualizar`
4. Confirmar la actualización

**Opción B - Desde Línea de Comandos:**
```bash
# Actualizar el módulo
odoo-bin -c /etc/odoo/odoo.conf -d nombre_db -u email_filter_manager --stop-after-init

# O si usas docker compose
docker compose exec odoo odoo -d nombre_db -u email_filter_manager --stop-after-init
```

### 6. Verificar la Actualización

**Comprobar versión del módulo:**
1. Ir a `Apps`
2. Buscar "Email Filter Manager"
3. Verificar que la versión sea `16.0.1.1.0`

---

## 🧪 Testing Post-Actualización

### Test 1: Verificar Método de Interceptación

Desde la consola de Odoo o shell:

```python
# Acceder al shell de Odoo
# docker compose exec odoo odoo shell -d nombre_db

# Verificar que el método correcto existe
import inspect
thread_model = env['mail.thread']
method = thread_model._notify_thread_by_email

# Debe existir y ser nuestro método
print(inspect.getsourcefile(method.__func__))
# Debe mostrar: .../email_filter_manager/models/mail_thread.py
```

### Test 2: Probar Filtros con Método de Test

```python
# Desde el shell de Odoo o código Python

# Configurar un usuario con filtros
user = env['res.users'].search([('login', '=', 'admin')], limit=1)

# Bloquear modelo sale.order
sale_model = env['ir.model'].search([('model', '=', 'sale.order')], limit=1)
user.email_blocked_models = [(6, 0, [sale_model.id])]
user.email_filter_enabled = True

# Probar el filtro
result = env['mail.thread'].test_email_filters(
    user.id,
    {
        'model': 'sale.order',
        'subject': 'Test de Pedido',
        'body': 'Contenido del test',
        'sender': 'test@example.com'
    }
)

print("Resultado del test:", result)
# Debe mostrar: should_receive = False (bloqueado)
```

### Test 3: Prueba Real de Bloqueo

**Setup:**
1. Configurar un usuario para bloquear emails del modelo `res.partner`
2. Activar `email_log_blocked = True` en ese usuario
3. Seguir un contacto como ese usuario

**Acción:**
1. Crear un comentario en un contacto que el usuario sigue
2. Verificar logs del servidor: Debe aparecer "Email Filter Manager: Blocked X notification(s)"
3. **Verificar email del usuario: NO debe haber recibido el email**

**Resultado esperado:**
- ✅ Log muestra email bloqueado
- ✅ Usuario NO recibe email en su cliente de correo
- ✅ Notificación sigue apareciendo en inbox de Odoo (chatter)

### Test 4: Verificar Filtros de Contenido

```python
# Crear filtro de contenido
filter = env['email.content.filter'].create({
    'name': 'Bloquear URGENTE',
    'user_id': user.id,
    'filter_type': 'subject',
    'filter_text': 'URGENTE',
    'action': 'block',
    'active': True,
})

# Probar
result = env['mail.thread'].test_email_filters(
    user.id,
    {
        'subject': 'URGENTE: Revisar esto',
        'body': 'Contenido',
    }
)

print("¿Debe recibir?:", result['should_receive'])
# Esperado: False
```

---

## 🔍 Verificación de Funcionamiento

### Síntomas de que FUNCIONA correctamente:

1. ✅ Logs muestran: `"Email Filter Manager: Blocked X notification(s)"`
2. ✅ Usuario NO recibe emails bloqueados en su cliente
3. ✅ Notificaciones inbox siguen funcionando normalmente
4. ✅ Método `test_email_filters()` retorna resultados coherentes

### Síntomas de que NO funciona:

1. ❌ Usuario recibe emails a pesar de tener filtros configurados
2. ❌ No aparecen logs de "Email Filter Manager"
3. ❌ Errores en logs de Odoo relacionados con `_notify_thread_by_email`

---

## 🔧 Resolución de Problemas

### Problema: "Método _notify_thread_by_email no encontrado"

**Causa**: El módulo no se actualizó correctamente.

**Solución**:
```bash
# Forzar actualización completa
odoo-bin -c /etc/odoo/odoo.conf -d nombre_db -u email_filter_manager -i email_filter_manager --stop-after-init
```

### Problema: "Los emails siguen llegando"

**Verificar**:
1. ¿El usuario tiene `email_filter_enabled = True`?
2. ¿Los filtros están configurados correctamente?
3. ¿El modelo está correctamente seleccionado?

**Debug**:
```python
# Verificar configuración del usuario
user = env['res.users'].browse(USER_ID)
print("Filtros activos:", user.email_filter_enabled)
print("Modelos bloqueados:", user.email_blocked_models.mapped('model'))
print("Acción por defecto:", user.email_default_action)
```

### Problema: "Error al actualizar el módulo"

**Solución**:
```bash
# Ver logs detallados
tail -f /var/log/odoo/odoo.log

# Actualizar con modo debug
odoo-bin -c /etc/odoo/odoo.conf -d nombre_db -u email_filter_manager --log-level=debug
```

---

## 🔄 Rollback (si es necesario)

Si necesitás volver a la versión anterior:

```bash
# 1. Detener Odoo
sudo systemctl stop odoo

# 2. Restaurar archivo original
cp /opt/odooce-demos/16/customcode/waikiservicios/waiki-odoomail/email_filter_manager/models/mail_thread.py.backup \
   /opt/odooce-demos/16/customcode/waikiservicios/waiki-odoomail/email_filter_manager/models/mail_thread.py

# 3. Restaurar base de datos
psql -U odoo -d nombre_db < backup_pre_upgrade_YYYYMMDD.sql

# 4. Reiniciar Odoo
sudo systemctl start odoo
```

**NOTA**: El rollback restaura el bug. Solo hacerlo en emergencias.

---

## 📊 Diferencias Técnicas

| Aspecto | Versión 1.0.0 (❌) | Versión 1.1.0 (✅) |
|---------|-------------------|-------------------|
| **Método sobreescrito** | `_notify_thread()` | `_notify_thread_by_email()` |
| **Punto de interceptación** | Después del envío | Antes del envío |
| **Bloqueo efectivo** | NO | SÍ |
| **Uso de filtros** | Solo para logs | Aplicado realmente |
| **Variable filtered_partners** | Calculada pero no usada | Pasada al super() |

---

## 📞 Soporte

Si experimentás problemas durante la actualización:

**Waiki Consultores en Sistemas**
- Email: soporte@waiki.com.ar
- Sitio web: https://www.waiki.com.ar

Incluí en tu consulta:
- Versión de Odoo
- Logs de error completos
- Pasos para reproducir el problema
- Configuración de filtros del usuario afectado
