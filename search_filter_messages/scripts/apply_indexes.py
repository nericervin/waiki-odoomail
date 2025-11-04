#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
Script para aplicar índices de optimización en la base de datos
Waiki Consultores en Sistemas

Uso:
    python apply_indexes.py --db nombre_db --user usuario --password clave [--host localhost] [--port 5432]
"""

import argparse
import psycopg2
import sys
import os
from datetime import datetime


def create_connection(db_name, user, password, host='localhost', port=5432):
    """
    Crear conexión a la base de datos PostgreSQL
    """
    try:
        conn = psycopg2.connect(
            database=db_name,
            user=user,
            password=password,
            host=host,
            port=port
        )
        conn.autocommit = False
        return conn
    except psycopg2.Error as e:
        print(f"Error al conectar a la base de datos: {e}")
        sys.exit(1)


def check_index_exists(cursor, index_name):
    """
    Verificar si un índice ya existe
    """
    query = """
        SELECT EXISTS (
            SELECT 1
            FROM pg_indexes
            WHERE indexname = %s
        )
    """
    cursor.execute(query, (index_name,))
    return cursor.fetchone()[0]


def create_indexes(conn):
    """
    Crear todos los índices de optimización
    """
    cursor = conn.cursor()
    indexes_created = []
    indexes_skipped = []
    errors = []

    # Definir los índices a crear
    indexes = [
        {
            'name': 'idx_mail_message_body_search_es',
            'sql': """
                CREATE INDEX idx_mail_message_body_search_es
                ON mail_message
                USING gin(to_tsvector('spanish',
                    COALESCE(body, '') || ' ' ||
                    COALESCE(subject, '') || ' ' ||
                    COALESCE(record_name, '')
                ))
            """,
            'description': 'Índice de búsqueda de texto completo en español'
        },
        {
            'name': 'idx_mail_message_body_trgm',
            'sql': """
                CREATE INDEX idx_mail_message_body_trgm
                ON mail_message
                USING gin(body gin_trgm_ops)
            """,
            'description': 'Índice trigram para búsquedas parciales',
            'requires_extension': 'pg_trgm'
        },
        {
            'name': 'idx_mail_message_subject',
            'sql': """
                CREATE INDEX idx_mail_message_subject
                ON mail_message(subject)
                WHERE subject IS NOT NULL
            """,
            'description': 'Índice para búsquedas por asunto'
        },
        {
            'name': 'idx_mail_message_date_desc',
            'sql': """
                CREATE INDEX idx_mail_message_date_desc
                ON mail_message(date DESC NULLS LAST)
            """,
            'description': 'Índice para ordenamiento por fecha'
        },
        {
            'name': 'idx_mail_message_author_id',
            'sql': """
                CREATE INDEX idx_mail_message_author_id
                ON mail_message(author_id)
                WHERE author_id IS NOT NULL
            """,
            'description': 'Índice para búsquedas por autor'
        },
        {
            'name': 'idx_mail_message_model_res_date',
            'sql': """
                CREATE INDEX idx_mail_message_model_res_date
                ON mail_message(model, res_id, date DESC)
                WHERE model = 'mail.channel'
            """,
            'description': 'Índice compuesto para canal y fecha'
        },
        {
            'name': 'idx_res_partner_name_search',
            'sql': """
                CREATE INDEX idx_res_partner_name_search
                ON res_partner(name)
                WHERE active = true
            """,
            'description': 'Índice para búsqueda en nombres de partners'
        },
        {
            'name': 'idx_mail_channel_message_ids',
            'sql': """
                CREATE INDEX idx_mail_channel_message_ids
                ON mail_channel_message_rel(mail_channel_id, mail_message_id)
            """,
            'description': 'Índice para mejorar JOINs con mail_channel'
        },
        {
            'name': 'idx_mail_message_recent',
            'sql': """
                CREATE INDEX idx_mail_message_recent
                ON mail_message(date DESC, model, res_id)
                WHERE date > (CURRENT_DATE - INTERVAL '6 months')
                  AND message_type = 'comment'
            """,
            'description': 'Índice parcial para mensajes recientes'
        }
    ]

    # Primero, activar extensiones necesarias
    try:
        print("\n=== Activando extensiones necesarias ===")
        cursor.execute("CREATE EXTENSION IF NOT EXISTS pg_trgm")
        conn.commit()
        print("✓ Extensión pg_trgm activada")
    except psycopg2.Error as e:
        print(f"⚠ Advertencia al activar extensión: {e}")
        conn.rollback()

    # Crear cada índice
    print("\n=== Creando índices de optimización ===")
    for index in indexes:
        try:
            # Verificar si requiere extensión
            if index.get('requires_extension') == 'pg_trgm':
                cursor.execute("SELECT EXISTS(SELECT 1 FROM pg_extension WHERE extname = 'pg_trgm')")
                if not cursor.fetchone()[0]:
                    print(f"⚠ Saltando {index['name']}: requiere extensión pg_trgm")
                    indexes_skipped.append(index['name'])
                    continue

            # Verificar si el índice ya existe
            if check_index_exists(cursor, index['name']):
                print(f"ℹ {index['name']} ya existe - saltando")
                indexes_skipped.append(index['name'])
            else:
                print(f"Creando {index['name']}: {index['description']}...", end=' ')
                cursor.execute(index['sql'])
                conn.commit()
                indexes_created.append(index['name'])
                print("✓")

        except psycopg2.Error as e:
            conn.rollback()
            errors.append(f"{index['name']}: {str(e)}")
            print(f"✗ Error: {e}")

    # Actualizar estadísticas
    try:
        print("\n=== Actualizando estadísticas ===")
        for table in ['mail_message', 'mail_channel', 'res_partner']:
            cursor.execute(f"ANALYZE {table}")
            print(f"✓ Estadísticas actualizadas para {table}")
        conn.commit()
    except psycopg2.Error as e:
        print(f"⚠ Error al actualizar estadísticas: {e}")
        conn.rollback()

    # Ajustar autovacuum
    try:
        print("\n=== Ajustando autovacuum ===")
        cursor.execute("""
            ALTER TABLE mail_message SET (
                autovacuum_vacuum_scale_factor = 0.1,
                autovacuum_analyze_scale_factor = 0.05
            )
        """)
        conn.commit()
        print("✓ Autovacuum ajustado para mail_message")
    except psycopg2.Error as e:
        print(f"⚠ Error al ajustar autovacuum: {e}")
        conn.rollback()

    # Mostrar resumen
    print("\n" + "=" * 50)
    print("RESUMEN DE EJECUCIÓN")
    print("=" * 50)
    print(f"✓ Índices creados: {len(indexes_created)}")
    if indexes_created:
        for idx in indexes_created:
            print(f"  - {idx}")

    print(f"ℹ Índices omitidos: {len(indexes_skipped)}")
    if indexes_skipped:
        for idx in indexes_skipped:
            print(f"  - {idx}")

    if errors:
        print(f"✗ Errores encontrados: {len(errors)}")
        for error in errors:
            print(f"  - {error}")

    # Verificar tamaño de índices
    try:
        print("\n=== Tamaño de índices creados ===")
        cursor.execute("""
            SELECT
                indexname,
                pg_size_pretty(pg_relation_size(indexrelid)) AS size
            FROM pg_indexes
            JOIN pg_class ON pg_class.relname = indexname
            WHERE indexname LIKE 'idx_%'
              AND tablename IN ('mail_message', 'mail_channel', 'res_partner', 'mail_channel_message_rel')
            ORDER BY pg_relation_size(indexrelid) DESC
            LIMIT 10
        """)
        results = cursor.fetchall()
        for idx_name, size in results:
            print(f"  {idx_name}: {size}")
    except psycopg2.Error as e:
        print(f"⚠ No se pudo obtener el tamaño de los índices: {e}")

    cursor.close()
    return len(indexes_created), len(indexes_skipped), len(errors)


def main():
    """
    Función principal
    """
    parser = argparse.ArgumentParser(
        description='Aplicar índices de optimización para Search Filter Messages'
    )
    parser.add_argument('--db', required=True, help='Nombre de la base de datos')
    parser.add_argument('--user', required=True, help='Usuario de PostgreSQL')
    parser.add_argument('--password', required=True, help='Contraseña de PostgreSQL')
    parser.add_argument('--host', default='localhost', help='Host de PostgreSQL (default: localhost)')
    parser.add_argument('--port', default=5432, type=int, help='Puerto de PostgreSQL (default: 5432)')
    parser.add_argument('--dry-run', action='store_true', help='Simular ejecución sin aplicar cambios')

    args = parser.parse_args()

    print("=" * 50)
    print("OPTIMIZACIÓN DE ÍNDICES - SEARCH FILTER MESSAGES")
    print("Waiki Consultores en Sistemas")
    print("=" * 50)
    print(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Base de datos: {args.db}")
    print(f"Host: {args.host}:{args.port}")
    print()

    if args.dry_run:
        print("MODO DRY-RUN: No se aplicarán cambios")
        return

    # Confirmar ejecución
    confirm = input("¿Desea continuar con la creación de índices? (s/n): ")
    if confirm.lower() != 's':
        print("Operación cancelada")
        return

    # Conectar y crear índices
    conn = create_connection(args.db, args.user, args.password, args.host, args.port)

    try:
        created, skipped, errors = create_indexes(conn)

        if errors == 0:
            print("\n✓ Proceso completado exitosamente")
            sys.exit(0)
        else:
            print(f"\n⚠ Proceso completado con {errors} errores")
            sys.exit(1)

    except Exception as e:
        print(f"\n✗ Error inesperado: {e}")
        sys.exit(1)
    finally:
        conn.close()


if __name__ == "__main__":
    main()