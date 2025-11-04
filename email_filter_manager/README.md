# Email Filter Manager

## Descripción y Propósito

Este módulo proporciona un sistema avanzado de filtros de email por usuario en Odoo, permitiendo a cada usuario configurar reglas personalizadas para controlar qué notificaciones por email recibe.

## Características Principales

### 1. Filtros por Modelo
- Bloquear emails de modelos específicos (facturas, pedidos, etc.)
- Configuración a nivel de usuario
- Vista de tabla completa para fácil navegación

### 2. Filtros por Subtipo
- Bloquear subtipos específicos de mensaje
- Control granular de notificaciones
- Vista de tabla completa mostrando modelo asociado

### 3. Filtros de Contenido Personalizado
- Filtros basados en asunto, contenido o remitente
- Soporte completo para expresiones regulares
- **Prioridad inteligente**: Filtros "Permitir" se evalúan antes que "Bloquear"
- Acciones de bloqueo o permiso con lógica optimizada
- Sensibilidad a mayúsculas configurable

### 4. Filtros por Rango Horario
- Control de emails por días y horas
- Múltiples rangos por usuario
- Soporte para zonas horarias
- Configuración flexible de días de la semana

### 5. Interceptación Inteligente
- Integración con mail.thread
- Aplicación automática de filtros
- Logging opcional de emails bloqueados
- Preservación de funcionalidad existente

## Requisitos Técnicos y Dependencias

### Módulos de Odoo Requeridos
- `base` - Funcionalidades base de Odoo
- `mail` - Sistema de mensajería de Odoo

### Versión de Odoo
- **Compatible con**: Odoo 16.0 Community Edition
- **Probado en**: Odoo 16.0

### Dependencias Python
- `pytz` - Para manejo de zonas horarias (incluido en Odoo)
- `re` - Para expresiones regulares (librería estándar)

## Instrucciones de Instalación

### 1. Preparación
1. Asegurar que el módulo esté en la ruta de addons
2. Reiniciar el servidor Odoo
3. Actualizar la lista de aplicaciones

### 2. Instalación
1. Ir a Apps en Odoo
2. Buscar "Email Filter Manager"
3. Hacer clic en "Instalar"
4. El módulo se instalará con datos de demostración

### 3. Verificación
1. Ir a Configuración > Usuarios y Empresas > Usuarios
2. Editar un usuario y verificar la pestaña "Filtros de Email"
3. Verificar que aparecen secciones: Configuración Básica, Filtros de Contenido, Modelos Bloqueados, Subtipos Bloqueados

## Configuración Técnica

### Modelos Creados
- `email.content.filter` - Filtros de contenido personalizado
- `email.time.range` - Rangos horarios para filtros

### Campos Agregados a res.users
- `email_blocked_models` - Many2many con ir.model
- `email_blocked_subtypes` - Many2many con mail.message.subtype
- `email_content_filters` - One2many con email.content.filter
- `email_time_ranges` - One2many con email.time.range
- `email_filter_enabled` - Boolean para activar/desactivar filtros
- `email_default_action` - Acción por defecto (allow/block)
- `email_log_blocked` - Boolean para logging de emails bloqueados

### Interceptación de Emails
El módulo extiende `mail.thread._notify_thread_by_email()` para:
1. Interceptar notificaciones ANTES de crear registros mail.mail
2. Filtrar destinatarios basándose en preferencias de usuario
3. Aplicar todos los filtros configurados (modelo, subtipo, contenido, horario)
4. Bloquear efectivamente el envío de emails no deseados
5. Registrar emails bloqueados en logs (opcional)
6. Mantener notificaciones inbox/SMS sin afectar

### Seguridad
- Acceso completo para usuarios internos
- Acceso completo para usuarios portal (solo sus propios filtros)
- Separación por usuario automática

## Uso del Sistema

### Configuración Personal
1. **Pestaña integrada**: Configuración > Usuarios > [Tu usuario] > Filtros de Email
2. **Interfaz unificada**: Todas las opciones en una sola pestaña

### Secciones Disponibles
1. **Configuración Básica**: Activar filtros, acción por defecto, logging
2. **Filtros de Contenido**: Tabla editable con regex y prioridad inteligente
3. **Modelos Bloqueados**: Vista completa de modelos del sistema
4. **Subtipos Bloqueados**: Vista completa de tipos de notificación

### Configuración por Administrador
- Los administradores pueden configurar filtros para cualquier usuario
- Vista consistente entre tabla de usuarios y perfil personal
- Interfaz optimizada con tablas de ancho completo

## Información de Soporte

### Contacto Técnico
- **Empresa**: Waiki Consultores en Sistemas
- **Email**: soporte@waiki.com.ar
- **Sitio web**: https://www.waiki.com.ar

### Resolución de Problemas
1. **Filtros no funcionan**: Verificar que `email_filter_enabled = True`
2. **No aparecen menús**: Verificar permisos de usuario
3. **Errores en rangos horarios**: Verificar formato de horas (0-24)
4. **Problemas con regex**: Verificar sintaxis de expresión regular

### Logs y Debugging
- Activar `email_log_blocked` para registrar emails bloqueados
- Revisar logs de Odoo para errores de filtrado
- Usar método `test_email_filters()` para pruebas

## Licencia

Este software está bajo licencia propietaria de Waiki Consultores en Sistemas. Todos los derechos reservados. Ver archivo `__manifest__.py` para términos completos de licencia.

## Notas de Versión

### Versión 16.0.1.1.0
- **FIX CRÍTICO**: Corrección del método de interceptación de emails
- Cambio de `_notify_thread()` a `_notify_thread_by_email()` para bloqueo efectivo
- Los filtros ahora REALMENTE previenen el envío de emails
- Mejoras en logging con información más detallada
- Agregado método `test_email_filters()` para pruebas sin envío
- Agregado contexto `email_filter_disabled` para deshabilitar filtros temporalmente

### Versión 16.0.1.0.0
- Implementación inicial
- Soporte para filtros por modelo, subtipo, contenido y tiempo
- Interfaz de usuario intuitiva
- Datos de demostración incluidos
- NOTA: Versión original con bug en interceptación (no bloqueaba efectivamente)