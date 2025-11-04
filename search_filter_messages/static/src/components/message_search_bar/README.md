# MessageSearchBar - Componente OWL Nativo

## Descripción

`MessageSearchBar` es una implementación alternativa del sistema de búsqueda usando un componente OWL puro, sin necesidad de parchear componentes existentes. Esta aproximación es más mantenible y compatible con futuras versiones de Odoo.

## Ventajas sobre el patch

1. **Mantenibilidad**: No depende de la estructura interna de otros componentes
2. **Reusabilidad**: Puede usarse en múltiples lugares
3. **Testing**: Más fácil de testear de forma aislada
4. **Actualizaciones**: Menor riesgo de romperse con actualizaciones de Odoo
5. **Modularidad**: Código completamente separado y organizado

## Cómo usar este componente

### Opción 1: Reemplazar el patch actual

1. **Desactivar el patch actual**:
   Comentar o eliminar la línea de patch en `search.js`:
   ```javascript
   // patch(ThreadViewTopbar.prototype, "bi_search_filter_messages.ThreadViewTopbarCustom", ThreadViewTopbarCustom);
   ```

2. **Registrar el nuevo componente**:
   Crear un archivo `registry.js`:
   ```javascript
   /** @odoo-module **/

   import { registry } from "@web/core/registry";
   import { MessageSearchBar } from "./message_search_bar";

   registry.category("components").add("MessageSearchBar", MessageSearchBar);
   ```

3. **Integrar en ThreadViewTopbar**:
   Modificar el template para incluir el componente:
   ```xml
   <t t-name="mail.ThreadViewTopbar" t-inherit="mail.ThreadViewTopbar" t-inherit-mode="extension">
       <xpath expr="//div[@class='o_ThreadViewTopbar_actions']" position="before">
           <MessageSearchBar
               threadView="threadViewTopbar.threadView"
               channelId="threadViewTopbar.thread?.id" />
       </xpath>
   </t>
   ```

### Opción 2: Usar como componente independiente

1. **Importar en tu componente**:
   ```javascript
   import { MessageSearchBar } from "@search_filter_messages/components/message_search_bar/message_search_bar";
   ```

2. **Declarar como sub-componente**:
   ```javascript
   static components = { MessageSearchBar };
   ```

3. **Usar en tu template**:
   ```xml
   <MessageSearchBar
       threadView="myThreadView"
       channelId="currentChannelId" />
   ```

## API del Componente

### Props

| Prop | Tipo | Requerido | Descripción |
|------|------|-----------|-------------|
| `threadView` | Object | No | Referencia al ThreadView actual |
| `channelId` | Number | No | ID del canal para búsquedas específicas |

### Eventos

El componente emite los siguientes eventos:

| Evento | Datos | Descripción |
|--------|-------|-------------|
| `search-applied` | `{results, type, term}` | Cuando se aplica una búsqueda |
| `search-cleared` | `{}` | Cuando se limpia la búsqueda |

### Métodos públicos

```javascript
// Ejecutar búsqueda programáticamente
component.executeSearch('content');

// Limpiar búsqueda
component.clearSearch();

// Validar término
component.validateSearch('término');
```

## Configuración

Las siguientes constantes pueden ser modificadas en el componente:

```javascript
this.MIN_SEARCH_LENGTH = 2;    // Longitud mínima del término
this.MAX_RESULTS = 100;        // Máximo de resultados
this.DEBOUNCE_DELAY = 300;     // Delay para debouncing (ms)
```

## Personalización de estilos

Los estilos están en `message_search_bar.scss`. Clases principales:

- `.o_message_search_bar`: Contenedor principal
- `.o_searchview_facet`: Faceta de búsqueda activa
- `.o_search_input_container`: Contenedor del input
- `.o_searchview_autocomplete`: Dropdown de opciones

## Ejemplo completo de integración

```javascript
/** @odoo-module **/

import { Component } from "@odoo/owl";
import { MessageSearchBar } from "@search_filter_messages/components/message_search_bar/message_search_bar";

export class MyCustomChat extends Component {
    static template = "my_module.MyCustomChat";
    static components = { MessageSearchBar };

    setup() {
        this.channelId = 1;
    }

    onSearchApplied(ev) {
        const { results, type, term } = ev.detail;
        console.log(`Búsqueda ${type}: "${term}" - ${results.length} resultados`);
        // Filtrar mensajes basado en results
        this.filterMessages(results);
    }

    filterMessages(messageIds) {
        // Implementar lógica de filtrado
    }
}
```

Template:
```xml
<t t-name="my_module.MyCustomChat">
    <div class="my_custom_chat">
        <MessageSearchBar
            channelId="channelId"
            t-on-search-applied="onSearchApplied" />
        <!-- Resto del chat -->
    </div>
</t>
```

## Migración desde el patch

Para migrar del sistema de patch al componente OWL puro:

1. **Backup**: Hacer backup del código actual
2. **Desactivar patch**: Comentar el patch en `search.js`
3. **Registrar componente**: Agregar al registry
4. **Actualizar templates**: Modificar templates para usar el componente
5. **Probar**: Verificar funcionalidad en desarrollo
6. **Deploy**: Desplegar a producción

## Compatibilidad

- Odoo 16.0+
- OWL Framework 2.0+
- Navegadores modernos (ES6+)

## Troubleshooting

### El componente no aparece
- Verificar que está registrado en el registry
- Comprobar que los assets están incluidos en `__manifest__.py`

### Los eventos no se disparan
- Verificar que se está usando `t-on-` correctamente en el template
- Comprobar que el listener está configurado

### Estilos no se aplican
- Verificar que el SCSS está compilado
- Limpiar cache del navegador

## Roadmap

Mejoras futuras planeadas:

- [ ] Búsqueda por rango de fechas
- [ ] Filtros combinados (AND/OR)
- [ ] Exportación de resultados
- [ ] Historial de búsquedas
- [ ] Sugerencias automáticas
- [ ] Búsqueda por expresiones regulares

---

*Desarrollado por Waiki Consultores en Sistemas*