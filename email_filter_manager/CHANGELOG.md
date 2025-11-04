# Changelog - Email Filter Manager

Todos los cambios notables en este módulo serán documentados en este archivo.

## [16.0.1.1.0] - 2025-10-29

### 🔴 CORRECCIÓN CRÍTICA
- **FIX**: Corregido el método de interceptación de emails que impedía el bloqueo efectivo
- El módulo ahora REALMENTE bloquea los emails según los filtros configurados
- Versión anterior (1.0.0) solo registraba estadísticas pero NO bloqueaba el envío

### Cambios Técnicos
- ✅ Cambiado de sobreescribir `_notify_thread()` a `_notify_thread_by_email()`
- ✅ Interceptación ahora ocurre ANTES de crear registros `mail.mail`
- ✅ Interceptación ANTES de enviar emails (punto correcto en el flujo)
- ✅ Filtrado aplicado a `recipients_data` en lugar de `message.partner_ids`
- ✅ Los destinatarios filtrados ahora se pasan correctamente al método `super()`

### Mejoras
- ➕ Agregado método `_prepare_message_data_for_filters()` mejorado
- ➕ Agregado método `test_email_filters()` para pruebas sin envío real
- ➕ Agregado contexto `email_filter_disabled` para bypass temporal de filtros
- ➕ Mejoras significativas en logging con más detalles
- ➕ Logs ahora incluyen: cantidad bloqueada, modelo, asunto truncado
- ➕ Manejo robusto de casos edge (sin partner_id, sin usuario, etc.)

### Documentación
- 📝 Actualizado README.md con método correcto de interceptación
- 📝 Agregadas notas de versión detalladas
- 📝 Documentados todos los parámetros del método `_notify_thread_by_email()`
- 📝 Agregado este archivo CHANGELOG.md

### Testing
- 🧪 Agregado método `test_email_filters()` para verificar filtros sin envío
- 🧪 El método retorna información detallada de evaluación de filtros
- 🧪 Incluye estadísticas completas de configuración del usuario

### Compatibilidad
- ✅ 100% compatible con Odoo 16.0 CE
- ✅ No rompe funcionalidad existente
- ✅ Mantiene notificaciones inbox/SMS sin modificar
- ✅ Compatible con módulos de OCA y otros terceros

---

## [16.0.1.0.0] - 2025-10-15

### ⚠️ Versión Original (CON BUG CRÍTICO)

**ADVERTENCIA**: Esta versión NO bloqueaba efectivamente los emails.

### Implementación Inicial
- ➕ Creación del módulo base
- ➕ Modelo `email.content.filter` para filtros de contenido
- ➕ Modelo `email.time.range` para filtros horarios
- ➕ Extensión de `res.users` con campos de configuración
- ➕ Wizards para copiar filtros entre usuarios
- ➕ Interfaz de usuario completa
- ➕ Vistas de configuración por usuario
- ➕ Datos de demostración

### Tipos de Filtros Implementados
- ✅ Filtros por modelo de Odoo
- ✅ Filtros por subtipo de mensaje
- ✅ Filtros por contenido (asunto, cuerpo, remitente)
- ✅ Filtros por rango horario
- ✅ Soporte para expresiones regulares
- ✅ Configuración de sensibilidad a mayúsculas

### Bug Conocido
- ❌ **BUG CRÍTICO**: Método `_notify_thread()` llamaba a `super()` ANTES de filtrar
- ❌ Variable `filtered_partners` se calculaba pero NUNCA se usaba
- ❌ Los emails se enviaban normalmente ignorando todos los filtros
- ❌ Solo se generaban logs de "emails bloqueados" pero no se bloqueaban

### Estado
- ⚠️ **OBSOLETA** - Actualizar inmediatamente a versión 16.0.1.1.0

---

## Formato

Este changelog sigue el formato de [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/).

### Tipos de cambios
- `➕ Agregado` - para nuevas funcionalidades
- `✅ Cambiado` - para cambios en funcionalidades existentes
- `🔴 Obsoleto` - para funcionalidades que serán eliminadas
- `❌ Eliminado` - para funcionalidades eliminadas
- `🔧 FIX` - para correcciones de bugs
- `🔒 Seguridad` - para cambios de seguridad
- `📝 Documentación` - para cambios en documentación
- `🧪 Testing` - para cambios en pruebas

---

## Información de Soporte

**Desarrollador**: Waiki Consultores en Sistemas
**Email**: soporte@waiki.com.ar
**Sitio web**: https://www.waiki.com.ar
