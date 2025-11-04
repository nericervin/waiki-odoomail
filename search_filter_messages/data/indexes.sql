-- ============================================================================
-- Índices recomendados para optimizar el módulo Search Filter Messages
-- Waiki Consultores en Sistemas
-- ============================================================================

-- IMPORTANTE: Ejecutar estos comandos en la base de datos PostgreSQL
-- con privilegios de administrador antes de usar el módulo en producción

-- ----------------------------------------------------------------------------
-- 1. Índice para búsqueda de texto completo en el cuerpo del mensaje
-- ----------------------------------------------------------------------------
-- Este índice usa GIN (Generalized Inverted Index) para búsquedas eficientes
-- de texto completo en español

-- Primero crear el índice para búsqueda en español
CREATE INDEX IF NOT EXISTS idx_mail_message_body_search_es
ON mail_message
USING gin(to_tsvector('spanish',
    COALESCE(body, '') || ' ' ||
    COALESCE(subject, '') || ' ' ||
    COALESCE(record_name, '')
));

-- Índice adicional para búsqueda en inglés (si es necesario)
CREATE INDEX IF NOT EXISTS idx_mail_message_body_search_en
ON mail_message
USING gin(to_tsvector('english', body));

-- ----------------------------------------------------------------------------
-- 2. Índice trigram para búsquedas parciales más eficientes
-- ----------------------------------------------------------------------------
-- Requiere la extensión pg_trgm

-- Activar extensión si no está activa
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- Crear índice trigram para búsquedas parciales en body
CREATE INDEX IF NOT EXISTS idx_mail_message_body_trgm
ON mail_message
USING gin(body gin_trgm_ops);

-- ----------------------------------------------------------------------------
-- 3. Índices B-tree para campos específicos
-- ----------------------------------------------------------------------------

-- Índice para búsquedas por asunto
CREATE INDEX IF NOT EXISTS idx_mail_message_subject
ON mail_message(subject)
WHERE subject IS NOT NULL;

-- Índice para búsquedas por fecha (ordenamiento)
CREATE INDEX IF NOT EXISTS idx_mail_message_date_desc
ON mail_message(date DESC NULLS LAST);

-- Índice para búsquedas por autor
CREATE INDEX IF NOT EXISTS idx_mail_message_author_id
ON mail_message(author_id)
WHERE author_id IS NOT NULL;

-- Índice compuesto para canal y fecha
CREATE INDEX IF NOT EXISTS idx_mail_message_model_res_date
ON mail_message(model, res_id, date DESC)
WHERE model = 'mail.channel';

-- ----------------------------------------------------------------------------
-- 4. Índices para relaciones
-- ----------------------------------------------------------------------------

-- Índice para la relación con res_partner (autores)
CREATE INDEX IF NOT EXISTS idx_res_partner_name_search
ON res_partner(name)
WHERE active = true;

-- Índice trigram para búsquedas parciales en nombres de partners
CREATE INDEX IF NOT EXISTS idx_res_partner_name_trgm
ON res_partner
USING gin(name gin_trgm_ops)
WHERE active = true;

-- ----------------------------------------------------------------------------
-- 5. Índices para mejorar JOINs
-- ----------------------------------------------------------------------------

-- Índice para mejorar el JOIN con mail_channel
CREATE INDEX IF NOT EXISTS idx_mail_channel_message_ids
ON mail_channel_message_rel(mail_channel_id, mail_message_id);

-- ----------------------------------------------------------------------------
-- 6. Índices parciales para optimizar consultas comunes
-- ----------------------------------------------------------------------------

-- Índice parcial para mensajes no eliminados
CREATE INDEX IF NOT EXISTS idx_mail_message_active
ON mail_message(model, res_id)
WHERE message_type = 'comment';

-- Índice parcial para mensajes recientes (últimos 6 meses)
CREATE INDEX IF NOT EXISTS idx_mail_message_recent
ON mail_message(date DESC, model, res_id)
WHERE date > (CURRENT_DATE - INTERVAL '6 months')
  AND message_type = 'comment';

-- ----------------------------------------------------------------------------
-- 7. Estadísticas y mantenimiento
-- ----------------------------------------------------------------------------

-- Actualizar estadísticas de las tablas
ANALYZE mail_message;
ANALYZE mail_channel;
ANALYZE res_partner;
ANALYZE mail_channel_message_rel;

-- ----------------------------------------------------------------------------
-- 8. Configuración de autovacuum (recomendado)
-- ----------------------------------------------------------------------------
-- Ajustar parámetros de autovacuum para tablas con alta actividad

ALTER TABLE mail_message SET (
    autovacuum_vacuum_scale_factor = 0.1,
    autovacuum_analyze_scale_factor = 0.05
);

-- ----------------------------------------------------------------------------
-- 9. Verificación de índices
-- ----------------------------------------------------------------------------
-- Query para verificar que todos los índices se crearon correctamente

SELECT
    schemaname,
    tablename,
    indexname,
    pg_size_pretty(pg_relation_size(indexrelid)) AS index_size
FROM pg_indexes
JOIN pg_class ON pg_class.relname = indexname
WHERE tablename IN ('mail_message', 'mail_channel', 'res_partner', 'mail_channel_message_rel')
  AND indexname LIKE 'idx_%'
ORDER BY tablename, indexname;

-- ----------------------------------------------------------------------------
-- NOTAS IMPORTANTES:
-- ----------------------------------------------------------------------------
-- 1. Estos índices pueden ocupar espacio significativo en disco
-- 2. La creación inicial puede tomar tiempo en bases de datos grandes
-- 3. Se recomienda ejecutar durante horas de bajo uso
-- 4. Monitorear el rendimiento después de aplicar los índices
-- 5. Considerar REINDEX periódicamente para mantener eficiencia

-- ----------------------------------------------------------------------------
-- ROLLBACK (en caso de necesitar revertir)
-- ----------------------------------------------------------------------------
-- DROP INDEX IF EXISTS idx_mail_message_body_search_es;
-- DROP INDEX IF EXISTS idx_mail_message_body_search_en;
-- DROP INDEX IF EXISTS idx_mail_message_body_trgm;
-- DROP INDEX IF EXISTS idx_mail_message_subject;
-- DROP INDEX IF EXISTS idx_mail_message_date_desc;
-- DROP INDEX IF EXISTS idx_mail_message_author_id;
-- DROP INDEX IF EXISTS idx_mail_message_model_res_date;
-- DROP INDEX IF EXISTS idx_res_partner_name_search;
-- DROP INDEX IF EXISTS idx_res_partner_name_trgm;
-- DROP INDEX IF EXISTS idx_mail_channel_message_ids;
-- DROP INDEX IF EXISTS idx_mail_message_active;
-- DROP INDEX IF EXISTS idx_mail_message_recent;