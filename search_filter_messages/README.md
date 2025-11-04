# Search Filter Messages - Módulo de Odoo

## Descripción

El módulo **Search Filter Messages** extiende las capacidades de búsqueda del sistema de mensajería de Odoo 16, permitiendo a los usuarios filtrar y buscar mensajes de manera eficiente dentro de canales, chats y vistas de mensajería.

## Características principales

### 🔍 Búsqueda avanzada
- **Búsqueda por contenido**: Encuentra mensajes por texto en el cuerpo
- **Búsqueda por asunto**: Localiza mensajes por título o asunto
- **Búsqueda por autor**: Filtra mensajes por nombre del remitente
- **Búsqueda en adjuntos**: Busca en nombres y tipos de archivos adjuntos

### 📅 Filtros de fecha
- **Filtros rápidos**: Hoy, Ayer, Esta semana, Última semana, Este mes, Último mes
- **Rango personalizado**: Selecciona fechas específicas de inicio y fin
- **Combinación con otros filtros**: Usa fechas junto con texto y autores

### 🔗 Búsqueda combinada
- **Múltiples criterios**: Busca en varios campos simultáneamente
- **Operadores lógicos**: Combina con AND (todos) u OR (cualquiera)
- **Filtros acumulativos**: Aplica texto + fecha + autor + adjuntos

### 📎 Gestión de adjuntos
- **Búsqueda por nombre**: Encuentra archivos por su nombre
- **Filtro por tipo**: PDF, Excel, Word, Imágenes, Videos, Archivos
- **Filtro por tamaño**: Define rangos mínimos y máximos
- **Vista dedicada**: Resultados específicos para archivos con descarga directa

### 💡 Funcionalidades destacadas
- **Componente de búsqueda avanzada**: Interfaz completa con pestañas
- **Dos modos de búsqueda**: Búsqueda simple y avanzada
- Interfaz intuitiva con dropdown autocomplete
- Navegación completa por teclado (Arrow keys + Enter)
- Atajo de teclado Alt+Q para acceso rápido
- Cache de búsquedas para mejor rendimiento
- Validación de entrada para prevenir errores
- Límite de 100 resultados para optimizar rendimiento
- **Vista dual de resultados**: Mensajes y Adjuntos
- **Preview de mensajes**: Snippets de contenido sin HTML

### 🎯 Contextos soportados
- Canales de chat activos
- Bandeja de entrada (Inbox)
- Mensajes destacados (Starred)
- Historial de mensajes

## Requisitos técnicos

### Dependencias
- Odoo 16.0+
- Módulo `mail` (incluido en Odoo base)
- Módulo `base` (incluido en Odoo base)

### Compatibilidad
- Navegadores modernos (Chrome 90+, Firefox 88+, Safari 14+, Edge 90+)
- JavaScript ES6+
- Python 3.8+

## Instalación

### 1. Copiar el módulo
```bash
# Copiar el módulo a la carpeta de addons
cp -r search_filter_messages /path/to/odoo/addons/
```

### 2. Actualizar lista de aplicaciones
- Ir a **Aplicaciones** en Odoo
- Hacer clic en **Actualizar lista de aplicaciones**
- Buscar "Search Filter Messages"
- Hacer clic en **Instalar**

### 3. Configuración post-instalación
No se requiere configuración adicional. El módulo está listo para usar inmediatamente después de la instalación.

## Configuración técnica

### Variables de configuración

El módulo define las siguientes constantes configurables en `models/mail_channel.py`:

```python
MAX_SEARCH_RESULTS = 100  # Número máximo de resultados por búsqueda
MIN_SEARCH_LENGTH = 2      # Longitud mínima del término de búsqueda
VALID_SEARCH_TYPES = ['content', 'subject', 'author']  # Tipos de búsqueda válidos
```

### Optimización de base de datos

Para mejorar el rendimiento de las búsquedas, se recomienda crear los siguientes índices:

```sql
-- Índice para búsquedas por contenido
CREATE INDEX idx_mail_message_body_search
ON mail_message USING gin(to_tsvector('spanish', body));

-- Índice para búsquedas por asunto
CREATE INDEX idx_mail_message_subject
ON mail_message(subject);

-- Índice para búsquedas por fecha
CREATE INDEX idx_mail_message_date
ON mail_message(date DESC);
```

## Arquitectura técnica

### Backend (Python)
- **Modelo extendido**: `mail.channel`
- **Métodos principales**:
  - `get_active_channel()`: Búsqueda principal en canales
  - `search_messages_multi_field()`: Búsqueda en múltiples campos
  - `get_search_statistics()`: Estadísticas del canal

### Frontend (JavaScript/OWL)
- **Componente parcheado**: `ThreadViewTopbar`
- **Tecnologías**: JavaScript ES6+, OWL Framework
- **Sin dependencias jQuery**: Usa APIs nativas del navegador

## API de desarrollo

### Método RPC para búsqueda

```javascript
// Ejemplo de llamada RPC desde JavaScript
const result = await this.rpc("/web/dataset/call_kw/mail.channel/get_active_channel", {
    model: 'mail.channel',
    method: 'get_active_channel',
    args: [channelId, searchTerm, searchType],
    kwargs: {}
});
```

### Búsqueda multi-campo

```python
# Ejemplo desde Python
channel = self.env['mail.channel'].browse(channel_id)
results = channel.search_messages_multi_field(
    channel_id=1,
    search_term="importante",
    search_in_all=True
)
```

## Seguridad

### Validaciones implementadas
- ✅ Validación de longitud mínima (2 caracteres)
- ✅ Sanitización HTML para prevenir XSS
- ✅ Límite de resultados para prevenir DoS
- ✅ Validación de tipos de búsqueda
- ✅ Escape de caracteres especiales

### Permisos
El módulo respeta los permisos existentes del módulo `mail`. Los usuarios solo pueden buscar en mensajes a los que tienen acceso.

## Rendimiento

### Optimizaciones implementadas
- Cache de búsquedas en frontend
- Límite de 100 resultados por búsqueda
- Índices recomendados para PostgreSQL
- Búsquedas asíncronas con async/await
- Debouncing en input de búsqueda

### Métricas esperadas
- Tiempo de respuesta: < 500ms para canales con < 1000 mensajes
- Uso de memoria: Mínimo, gracias al límite de resultados
- Escalabilidad: Soporta canales con miles de mensajes

## Solución de problemas

### Problema: No aparecen resultados de búsqueda
**Solución**:
- Verificar que el término tiene al menos 2 caracteres
- Comprobar que el tipo de búsqueda es correcto
- Revisar logs en `/var/log/odoo/odoo.log`

### Problema: Búsquedas lentas
**Solución**:
- Crear los índices recomendados en PostgreSQL
- Reducir MAX_SEARCH_RESULTS si es necesario
- Verificar el tamaño de la tabla mail_message

### Problema: Error al instalar
**Solución**:
- Verificar que Odoo es versión 16.0+
- Comprobar que el módulo mail está instalado
- Revisar permisos de la carpeta del módulo

## Estructura de archivos

```
search_filter_messages/
├── __init__.py                   # Inicialización del módulo
├── __manifest__.py               # Configuración del módulo
├── models/
│   ├── __init__.py
│   └── mail_channel.py          # Lógica de búsqueda backend
├── static/
│   ├── src/
│   │   ├── components/          # Componentes OWL
│   │   ├── js/                  # JavaScript principal
│   │   └── scss/               # Estilos CSS
└── security/
    └── ir.model.access.csv      # Permisos de acceso
```

## Changelog

### Versión 16.0.0.2 (2024)
- ✅ Refactorización completa eliminando jQuery
- ✅ Mejora en validación de entrada
- ✅ Implementación de límites de búsqueda
- ✅ Agregado cache de búsquedas
- ✅ Documentación completa
- ✅ Manejo de errores mejorado

### Versión 16.0.0.1 (Original)
- Versión inicial del módulo
- Funcionalidad básica de búsqueda

## Soporte

Para obtener soporte técnico:

**Waiki Consultores en Sistemas**
- Email: soporte@waikiservicios.com
- Teléfono: [Contactar con soporte]
- Documentación: [URL de documentación]

## Licencia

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

## Créditos

- **Autor**: Waiki Consultores en Sistemas
- **Equipo de desarrollo**: Waiki Development Team
- **Mantenedor**: Waiki Consultores en Sistemas

---

*Última actualización: Noviembre 2024*