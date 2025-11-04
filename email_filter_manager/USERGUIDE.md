# Guía del Usuario - Email Filter Manager

## ¿Qué es Email Filter Manager?

Email Filter Manager es una herramienta que te permite controlar qué emails y notificaciones recibes de Odoo. Con este módulo puedes configurar filtros personalizados para bloquear emails no deseados y recibir solo las notificaciones que realmente necesitas.

## Beneficios para el Usuario

### ✅ Control Total de Notificaciones
- **Menos spam**: Bloquea emails no deseados automáticamente
- **Mejor productividad**: Solo recibes notificaciones relevantes
- **Personalización**: Cada usuario configura sus propios filtros

### ✅ Múltiples Tipos de Filtros
- **Por modelo**: No recibir emails de facturas, pedidos, etc.
- **Por contenido**: Bloquear emails con palabras específicas
- **Por horario**: Solo recibir emails en horario de trabajo
- **Por subtipo**: Separar comentarios de notificaciones importantes

### ✅ Fácil de Usar
- **Interfaz intuitiva**: Todo en una pestaña integrada
- **Tablas completas**: Vistas amplias y fáciles de navegar
- **Sin programación**: Todo por interfaz gráfica
- **Prioridad inteligente**: Los filtros "Permitir" tienen preferencia automática

## Casos de Uso Recomendados

### 1. Bloquear Notificaciones de Trabajo Fuera de Horario
**Situación**: No quieres recibir emails de trabajo después de las 18:00 o los fines de semana.

**Solución**:
1. Crear un rango horario "Horario Laboral" (9:00-18:00, Lunes-Viernes)
2. Configurar acción "Permitir solo en este horario"
3. Resultado: Solo recibirás emails durante tu horario de trabajo

### 2. Filtrar Emails de Ciertos Módulos
**Situación**: Recibes demasiadas notificaciones de facturas o pedidos que no te interesan.

**Solución**:
1. Ir a "Modelos Bloqueados"
2. Seleccionar "Factura de Cliente" y "Pedido de Venta"
3. Resultado: No recibirás más emails de esos módulos

### 3. Filtrar Emails con Prioridad Inteligente
**Situación**: Quieres bloquear emails con "SPAM" pero siempre permitir los "URGENTES".

**Solución**:
1. Crear filtro "URGENTE" con acción "Permitir"
2. Crear filtro "SPAM" con acción "Bloquear"  
3. Resultado: Los emails urgentes siempre pasarán, incluso si contienen "SPAM"
**Ventaja**: Los filtros "Permitir" se evalúan primero automáticamente

## Instrucciones Paso a Paso

### Acceso Rápido a Tus Filtros

#### Opción 1: Desde el Menú Principal
1. Hacer clic en tu **avatar/foto** (esquina superior derecha)
2. Seleccionar **"Preferencias"**
3. Ir a la pestaña **"Filtros de Email"**

#### Opción 2: Desde Configuración
1. Ir a **Configuración > Usuarios y Empresas > Usuarios**
2. Buscar y abrir tu usuario
3. Ir a la pestaña **"Filtros de Email"**

### Configuración Básica

#### 1. Activar/Desactivar Filtros
- **Filtros de Email Activos**: Marca/desmarca para activar tus filtros
- **Acción por Defecto**: 
  - "Permitir por defecto" = Solo bloquea lo que configures
  - "Bloquear por defecto" = Solo permite lo que configures

#### 2. Configurar Filtros de Contenido
1. En la sección **"Filtros de Contenido"**
2. Hacer clic en **"Agregar una línea"** en la tabla
3. Completar los campos directamente en la tabla:
   - **Nombre**: Descripción del filtro
   - **Tipo**: Asunto, Contenido, Remitente o Ambos
   - **Texto**: Palabra o frase a buscar
   - **Acción**: Permitir o Bloquear
   - **Activo**: Marcar para activar
   - **Sensible a mayúsculas** y **Usar regex**: Para opciones avanzadas

#### 3. Configurar Modelos Bloqueados
1. En la sección **"Modelos Bloqueados"**
2. La tabla muestra todos los modelos disponibles
3. Seleccionar los modelos que no quieres recibir (ej: "Factura de Cliente")
4. Los emails de esos modelos serán bloqueados automáticamente

#### 4. Configurar Subtipos Bloqueados  
1. En la sección **"Subtipos Bloqueados"**
2. La tabla muestra todos los subtipos y sus modelos asociados
3. Seleccionar tipos como "Comentarios", "Notificaciones", etc.
4. Solo recibirás los subtipos que NO estén bloqueados

### Funcionalidades Avanzadas

#### Prioridad de Filtros de Contenido
**¡IMPORTANTE!** Los filtros de contenido tienen **prioridad inteligente**:

1. **Primero se evalúan todos los filtros "Permitir"**
   - Si alguno coincide, el email se permite inmediatamente
   
2. **Luego se evalúan todos los filtros "Bloquear"**  
   - Solo si no hubo coincidencias "Permitir"
   
3. **Beneficio**: Puedes crear "listas blancas" que siempre funcionan

**Ejemplo práctico**:
- Filtro: "trabajo" → Bloquear
- Filtro: "urgente" → Permitir  
- Email: "trabajo urgente" → **SE PERMITE** (porque "urgente" se evalúa primero)

#### Opciones Avanzadas de Contenido
- **Sensible a Mayúsculas**: Distingue entre "SPAM" y "spam"
- **Usar Expresión Regular**: Para patrones complejos (requiere conocimiento técnico)
- **Tipos de filtro**:
  - **Asunto**: Solo busca en el asunto del email
  - **Contenido**: Solo busca en el cuerpo del mensaje
  - **Remitente**: Solo busca en el email del que envía
  - **Ambos**: Busca en asunto Y contenido

#### Interfaz Optimizada
- **Tablas de ancho completo**: Mejor visibilidad de datos
- **Edición directa**: Modifica filtros sin abrir formularios
- **Vista unificada**: Todo en una sola pestaña
- **Consistencia**: Misma interfaz en perfil personal y administración

## Preguntas Frecuentes

### ¿Cómo sé si mis filtros están funcionando?
**R**: Puedes activar la opción "Registrar Emails Bloqueados" en la configuración básica. Esto creará logs de los emails que fueron bloqueados por tus filtros.

### ¿Puedo tener múltiples rangos horarios?
**R**: Sí, puedes crear tantos rangos como necesites. Por ejemplo, uno para "Horario de trabajo" y otro para "Fines de semana".

### ¿Qué pasa si un email coincide con múltiples filtros?
**R**: Los filtros "Permitir" siempre tienen prioridad. Si hay conflicto entre "Permitir" y "Bloquear", siempre gana "Permitir". Esto te permite crear excepciones fácilmente.

### ¿Los filtros afectan emails ya recibidos?
**R**: No, los filtros solo afectan emails nuevos. Los emails ya recibidos permanecen en tu bandeja.

### ¿Puedo desactivar temporalmente todos mis filtros?
**R**: Sí, simplemente desmarca "Filtros de Email Activos" en la configuración básica.

### ¿Los administradores pueden ver mis filtros?
**R**: Los administradores pueden configurar filtros para cualquier usuario, pero normalmente cada usuario gestiona sus propios filtros.

## Mejores Prácticas

### ✅ Configuración Recomendada para Nuevos Usuarios
1. **Empezar simple**: Solo usar "Modelos Bloqueados" inicialmente
2. **Probar gradualmente**: Agregar filtros de contenido de a uno
3. **Mantener activo el log**: Para ver qué se está bloqueando
4. **Usar acción "Permitir por defecto"**: Más seguro para empezar

### ✅ Para Usuarios Avanzados
1. **Combinar filtros**: Usar rangos horarios + filtros de contenido
2. **Expresiones regulares**: Para patrones complejos de texto
3. **Múltiples rangos**: Para diferentes situaciones (trabajo/personal)
4. **Monitoreo regular**: Revisar logs periódicamente

### ✅ Errores Comunes a Evitar
- **Filtros muy restrictivos**: Podrías perder emails importantes
- **No probar los filtros**: Siempre verificar que funcionan como esperabas
- **Olvidar la zona horaria**: Verificar que los horarios sean correctos
- **Regex incorrectas**: Si no conoces regex, usar filtros simples

## Información de Soporte

Si tienes dudas sobre el uso de este módulo:

**Contacto de Soporte**:
- **Email**: soporte@waiki.com.ar
- **Web**: https://www.waiki.com.ar

**Recursos Adicionales**:
- Manual técnico completo (README.md)
- Documentación de Odoo sobre emails
- Capacitaciones personalizadas disponibles

## Próximos Pasos

Una vez que te familiarices con Email Filter Manager:

1. **Optimiza tus filtros**: Revisa qué emails sigues recibiendo y ajusta
2. **Comparte conocimiento**: Enseña a otros usuarios de tu empresa
3. **Sugiere mejoras**: Envía feedback sobre funcionalidades adicionales
4. **Explora integraciones**: Combina con otros módulos de productividad

¡Disfruta de una bandeja de entrada más organizada y productiva!