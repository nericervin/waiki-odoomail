# Changelog - Search Filter Messages

Todos los cambios notables en este módulo serán documentados en este archivo.

El formato está basado en [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/),
y este proyecto adhiere a [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [16.0.1.0] - 2024-11-03

### Añadido - FUNCIONALIDADES AVANZADAS
- 📅 **Filtros de fecha** completos:
  - Filtros rápidos: Hoy, Ayer, Esta semana, Última semana, Este mes, Último mes
  - Rango personalizado con selector de fechas
  - Búsqueda por períodos específicos
- 🔗 **Búsqueda combinada** con múltiples criterios:
  - Búsqueda simultánea en contenido, asunto, autor y adjuntos
  - Operadores AND/OR para combinar criterios
  - Filtros por múltiples autores simultáneamente
- 📎 **Búsqueda en archivos adjuntos**:
  - Búsqueda por nombre de archivo
  - Filtro por tipo de archivo (PDF, Excel, Word, Imágenes, Videos, Archivos)
  - Filtro por tamaño de archivo (mínimo/máximo)
  - Búsqueda por usuario que subió el archivo
  - Vista dedicada de resultados de adjuntos con descarga directa
- 🎨 **Componente de búsqueda avanzada** (AdvancedMessageSearch):
  - Interfaz con pestañas para organizar filtros
  - Vista de resultados dual (mensajes/adjuntos)
  - Preview de mensajes con snippets
  - Contador de resultados en tiempo real
  - Indicadores visuales de filtros activos

### Mejorado
- 📊 **Backend optimizado** con nuevos métodos:
  - `advanced_search_messages()`: Búsqueda con múltiples parámetros
  - `search_in_attachments()`: Búsqueda especializada en adjuntos
  - `_build_text_search_domain()`: Construcción dinámica de dominios
  - `_build_date_filter_domain()`: Manejo de filtros de fecha
  - `_build_attachment_type_domain()`: Filtros por tipo MIME
- 🚀 **Rendimiento mejorado**:
  - Cache ampliado para búsquedas complejas
  - Queries optimizadas con dominios específicos
  - Paginación implícita en resultados
- 🌐 **Internacionalización**:
  - Todas las nuevas cadenas preparadas para traducción
  - Formatos de fecha localizados

### Técnico
- Nuevas dependencias Python: `datetime`, `dateutil`
- Componentes OWL adicionales con templates y estilos
- Métodos RPC extendidos para búsquedas avanzadas
- Soporte para múltiples tipos MIME en adjuntos

## [16.0.0.2] - 2024-11-03

### Añadido
- ✨ Cache de búsquedas en frontend para mejorar rendimiento
- 📝 Documentación completa (README.md, USERGUIDE.md, CHANGELOG.md)
- 🔒 Validación exhaustiva de entrada de usuario
- 🚀 Límite configurable de resultados (máximo 100)
- ⌨️ Soporte para tecla Escape para cerrar búsqueda
- 💾 Métodos adicionales para búsqueda multi-campo
- 📊 Método para obtener estadísticas del canal
- 🐛 Logging detallado para debugging
- 🌐 Preparación para traducciones (i18n ready)

### Cambiado
- ♻️ **REFACTORIZACIÓN MAYOR**: Eliminación completa de jQuery
- 🔧 Migración a JavaScript vanilla ES6+
- 📦 Uso correcto del servicio RPC de Odoo
- 🏗️ Reestructuración completa del código Python
- 🎨 Mejora significativa en la estructura del código
- 📈 Optimización de queries con límites y ordenamiento
- 🔍 Mejora en el manejo de errores con try/catch
- 💡 Agregado de comentarios JSDoc en JavaScript

### Corregido
- 🐛 Problema de iteración en método `get_active_channel`
- 🔒 Vulnerabilidad XSS mediante sanitización HTML
- ⚡ Problemas de rendimiento con canales grandes
- 🎯 Manejo correcto de canales múltiples
- 🔧 Validación de tipos de búsqueda
- 📱 Compatibilidad con navegadores modernos

### Seguridad
- 🔐 Validación de entrada contra caracteres peligrosos
- 🛡️ Escape HTML para prevenir inyección de código
- ⚠️ Límites para prevenir ataques DoS
- 🔒 Validación de longitud mínima y máxima

### Técnico
- Eliminación de dependencias: jQuery, Underscore.js
- Nuevas dependencias: Ninguna (usa APIs nativas)
- Python 3.8+ requerido
- Odoo 16.0+ requerido

## [16.0.0.1] - 2024-01-01

### Añadido
- 🎉 Lanzamiento inicial del módulo
- 🔍 Búsqueda básica por contenido, asunto y autor
- 🖱️ Interfaz con dropdown de opciones
- ⌨️ Navegación básica con teclado
- 🎨 Estilos CSS básicos

### Conocidos
- Uso de jQuery (obsoleto en Odoo 16)
- Sin validación de entrada
- Sin límites en resultados
- Problemas de rendimiento con muchos mensajes

## Guía de versionado

- **Mayor (X.0.0)**: Cambios incompatibles con versiones anteriores
- **Menor (0.X.0)**: Nuevas funcionalidades compatibles con versiones anteriores
- **Parche (0.0.X)**: Corrección de errores compatibles con versiones anteriores

## Enlaces

- [README.md](./README.md) - Documentación técnica
- [USERGUIDE.md](./USERGUIDE.md) - Guía de usuario
- [Soporte](mailto:soporte@waikiservicios.com) - Contacto de soporte

---

*Mantenido por Waiki Consultores en Sistemas*
*© 2024 Waiki - Todos los derechos reservados*