#!/usr/bin/env python3
"""
Advanced Database Manager
A comprehensive SQLite database management tool with query execution,
schema analysis, data import/export, backup/restore, and performance optimization.

Author: Sodamade Tools Collection
Version: 1.0.0
"""

import argparse
import sqlite3
import json
import csv
import os
import sys
import shutil
from datetime import datetime
import re
from pathlib import Path
import tempfile
import gzip

class DatabaseManager:
    """Advanced SQLite database manager"""
    
    def __init__(self, db_path):
        self.db_path = db_path
        self.connection = None
        self.cursor = None
        
    def connect(self):
        """Connect to database"""
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row  # Enable column access by name
            self.cursor = self.connection.cursor()
            return True
        except sqlite3.Error as e:
            print(f"❌ Database connection failed: {e}")
            return False
            
    def disconnect(self):
        """Disconnect from database"""
        if self.cursor:
            self.cursor.close()
        if self.connection:
            self.connection.close()
            
    def __enter__(self):
        self.connect()
        return self
        
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.disconnect()
        
    def execute_query(self, query, params=None, fetch_all=True):
        """Execute SQL query with error handling"""
        try:
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
                
            if query.strip().upper().startswith(('SELECT', 'PRAGMA')):
                return self.cursor.fetchall() if fetch_all else self.cursor.fetchone()
            else:
                self.connection.commit()
                return self.cursor.rowcount
                
        except sqlite3.Error as e:
            print(f"❌ Query execution failed: {e}")
            print(f"Query: {query[:100]}...")
            return None
            
    def get_schema_info(self):
        """Get comprehensive database schema information"""
        schema_info = {
            'tables': {},
            'indexes': {},
            'triggers': {},
            'views': {},
            'database_info': {}
        }
        
        # Get database info
        db_info = self.execute_query("PRAGMA database_list")
        if db_info:
            schema_info['database_info'] = {
                'file': db_info[0]['file'],
                'name': db_info[0]['name']
            }
            
        # Get file size
        if os.path.exists(self.db_path):
            schema_info['database_info']['size'] = os.path.getsize(self.db_path)
            schema_info['database_info']['size_mb'] = round(os.path.getsize(self.db_path) / 1024 / 1024, 2)
            
        # Get tables
        tables = self.execute_query(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )
        
        if tables:
            for table in tables:
                table_name = table['name']
                schema_info['tables'][table_name] = self._get_table_info(table_name)
                
        # Get indexes
        indexes = self.execute_query(
            "SELECT name, tbl_name, sql FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_%'"
        )
        
        if indexes:
            for index in indexes:
                schema_info['indexes'][index['name']] = {
                    'table': index['tbl_name'],
                    'sql': index['sql']
                }
                
        # Get triggers
        triggers = self.execute_query(
            "SELECT name, tbl_name, sql FROM sqlite_master WHERE type='trigger'"
        )
        
        if triggers:
            for trigger in triggers:
                schema_info['triggers'][trigger['name']] = {
                    'table': trigger['tbl_name'],
                    'sql': trigger['sql']
                }
                
        # Get views
        views = self.execute_query(
            "SELECT name, sql FROM sqlite_master WHERE type='view'"
        )
        
        if views:
            for view in views:
                schema_info['views'][view['name']] = {
                    'sql': view['sql']
                }
                
        return schema_info
        
    def _get_table_info(self, table_name):
        """Get detailed information about a specific table"""
        table_info = {
            'columns': [],
            'row_count': 0,
            'indexes': [],
            'foreign_keys': [],
            'create_sql': ''
        }
        
        # Get column information
        columns = self.execute_query(f"PRAGMA table_info({table_name})")
        if columns:
            for col in columns:
                table_info['columns'].append({
                    'name': col['name'],
                    'type': col['type'],
                    'not_null': bool(col['notnull']),
                    'default_value': col['dflt_value'],
                    'primary_key': bool(col['pk'])
                })
                
        # Get row count
        count_result = self.execute_query(f"SELECT COUNT(*) as count FROM {table_name}")
        if count_result:
            table_info['row_count'] = count_result[0]['count']
            
        # Get table indexes
        indexes = self.execute_query(f"PRAGMA index_list({table_name})")
        if indexes:
            for index in indexes:
                index_info = self.execute_query(f"PRAGMA index_info({index['name']})")
                columns = [col['name'] for col in index_info] if index_info else []
                table_info['indexes'].append({
                    'name': index['name'],
                    'unique': bool(index['unique']),
                    'columns': columns
                })
                
        # Get foreign keys
        foreign_keys = self.execute_query(f"PRAGMA foreign_key_list({table_name})")
        if foreign_keys:
            for fk in foreign_keys:
                table_info['foreign_keys'].append({
                    'column': fk['from'],
                    'references_table': fk['table'],
                    'references_column': fk['to'],
                    'on_update': fk['on_update'],
                    'on_delete': fk['on_delete']
                })
                
        # Get CREATE SQL
        create_sql = self.execute_query(
            f"SELECT sql FROM sqlite_master WHERE type='table' AND name='{table_name}'"
        )
        if create_sql and create_sql[0]['sql']:
            table_info['create_sql'] = create_sql[0]['sql']
            
        return table_info
        
    def analyze_performance(self):
        """Analyze database performance and suggest optimizations"""
        analysis = {
            'database_stats': {},
            'table_stats': {},
            'index_usage': {},
            'recommendations': []
        }
        
        # Database-level statistics
        page_count = self.execute_query("PRAGMA page_count")
        page_size = self.execute_query("PRAGMA page_size")
        freelist_count = self.execute_query("PRAGMA freelist_count")
        
        if page_count and page_size and freelist_count:
            total_pages = page_count[0][0]
            page_sz = page_size[0][0]
            free_pages = freelist_count[0][0]
            
            analysis['database_stats'] = {
                'total_pages': total_pages,
                'page_size': page_sz,
                'free_pages': free_pages,
                'database_size': total_pages * page_sz,
                'free_space': free_pages * page_sz,
                'fragmentation_percent': round((free_pages / total_pages) * 100, 2) if total_pages > 0 else 0
            }
            
            # Recommendations based on fragmentation
            if analysis['database_stats']['fragmentation_percent'] > 10:
                analysis['recommendations'].append(
                    f"High fragmentation ({analysis['database_stats']['fragmentation_percent']}%). Consider running VACUUM."
                )
                
        # Table statistics
        tables = self.execute_query(
            "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'"
        )
        
        if tables:
            for table in tables:
                table_name = table['name']
                
                # Get table size estimation
                row_count = self.execute_query(f"SELECT COUNT(*) as count FROM {table_name}")
                
                if row_count:
                    count = row_count[0]['count']
                    analysis['table_stats'][table_name] = {
                        'row_count': count,
                        'estimated_size': count * 100  # Rough estimation
                    }
                    
                    # Check for tables without primary keys
                    table_info = self.execute_query(f"PRAGMA table_info({table_name})")
                    has_pk = any(col['pk'] for col in table_info) if table_info else False
                    
                    if not has_pk and count > 1000:
                        analysis['recommendations'].append(
                            f"Table '{table_name}' has no primary key and {count} rows. Consider adding a primary key."
                        )
                        
        # Check for unused indexes
        indexes = self.execute_query(
            "SELECT name FROM sqlite_master WHERE type='index' AND name NOT LIKE 'sqlite_%'"
        )
        
        if indexes:
            for index in indexes:
                index_name = index['name']
                # This is a simplified check - in practice, you'd need query plan analysis
                analysis['index_usage'][index_name] = {
                    'exists': True,
                    'recommendation': 'Monitor usage with EXPLAIN QUERY PLAN'
                }
                
        return analysis
        
    def backup_database(self, backup_path, compress=False):
        """Create database backup"""
        try:
            if compress:
                # Create compressed backup
                with open(self.db_path, 'rb') as f_in:
                    with gzip.open(backup_path, 'wb') as f_out:
                        shutil.copyfileobj(f_in, f_out)
            else:
                # Simple file copy
                shutil.copy2(self.db_path, backup_path)
                
            backup_size = os.path.getsize(backup_path)
            original_size = os.path.getsize(self.db_path)
            
            print(f"✅ Backup created: {backup_path}")
            print(f"Original size: {original_size:,} bytes")
            print(f"Backup size: {backup_size:,} bytes")
            
            if compress:
                compression_ratio = (1 - backup_size / original_size) * 100
                print(f"Compression: {compression_ratio:.1f}%")
                
            return True
            
        except Exception as e:
            print(f"❌ Backup failed: {e}")
            return False
            
    def restore_database(self, backup_path, confirm=True):
        """Restore database from backup"""
        if confirm:
            response = input(f"⚠️  This will overwrite '{self.db_path}'. Continue? (y/N): ")
            if response.lower() != 'y':
                print("Restore cancelled")
                return False
                
        try:
            # Disconnect from current database
            self.disconnect()
            
            if backup_path.endswith('.gz'):
                # Restore from compressed backup
                with gzip.open(backup_path, 'rb') as f_in:
                    with open(self.db_path, 'wb') as f_out:
                        shutil.copyfileobj(f_in, f_out)
            else:
                # Simple file copy
                shutil.copy2(backup_path, self.db_path)
                
            # Reconnect
            self.connect()
            
            print(f"✅ Database restored from: {backup_path}")
            return True
            
        except Exception as e:
            print(f"❌ Restore failed: {e}")
            return False
            
    def export_data(self, output_file, format='json', table=None, query=None):
        """Export data to various formats"""
        try:
            if query:
                data = self.execute_query(query)
                if not data:
                    print("❌ Query returned no data")
                    return False
            elif table:
                data = self.execute_query(f"SELECT * FROM {table}")
                if not data:
                    print(f"❌ Table '{table}' is empty or doesn't exist")
                    return False
            else:
                print("❌ Either table or query must be specified")
                return False
                
            if format.lower() == 'json':
                # Convert sqlite3.Row objects to dictionaries
                json_data = [dict(row) for row in data]
                with open(output_file, 'w', encoding='utf-8') as f:
                    json.dump(json_data, f, indent=2, default=str)
                    
            elif format.lower() == 'csv':
                with open(output_file, 'w', newline='', encoding='utf-8') as f:
                    if data:
                        writer = csv.DictWriter(f, fieldnames=data[0].keys())
                        writer.writeheader()
                        for row in data:
                            writer.writerow(dict(row))
                            
            elif format.lower() == 'sql':
                # Export as INSERT statements
                with open(output_file, 'w', encoding='utf-8') as f:
                    if table and data:
                        columns = list(data[0].keys())
                        f.write(f"-- Data export for table: {table}\n")
                        f.write(f"-- Generated: {datetime.now()}\n\n")
                        
                        for row in data:
                            values = []
                            for value in row:
                                if value is None:
                                    values.append('NULL')
                                elif isinstance(value, str):
                                    values.append(f"'{value.replace("'", "''")}'")
                                else:
                                    values.append(str(value))
                                    
                            f.write(f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({', '.join(values)});\n")
                            
            else:
                print(f"❌ Unsupported format: {format}")
                return False
                
            print(f"✅ Data exported to {output_file} ({format.upper()} format)")
            print(f"Records exported: {len(data)}")
            return True
            
        except Exception as e:
            print(f"❌ Export failed: {e}")
            return False
            
    def import_data(self, input_file, table, format='json', create_table=False):
        """Import data from various formats"""
        try:
            if format.lower() == 'json':
                with open(input_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                if not data:
                    print("❌ No data found in JSON file")
                    return False
                    
                if create_table:
                    self._create_table_from_data(table, data[0])
                    
                # Insert data
                columns = list(data[0].keys())
                placeholders = ', '.join(['?' for _ in columns])
                query = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})"
                
                for row in data:
                    values = [row.get(col) for col in columns]
                    self.execute_query(query, values)
                    
            elif format.lower() == 'csv':
                with open(input_file, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    data = list(reader)
                    
                if not data:
                    print("❌ No data found in CSV file")
                    return False
                    
                if create_table:
                    self._create_table_from_data(table, data[0])
                    
                # Insert data
                columns = list(data[0].keys())
                placeholders = ', '.join(['?' for _ in columns])
                query = f"INSERT INTO {table} ({', '.join(columns)}) VALUES ({placeholders})"
                
                for row in data:
                    values = [row.get(col) for col in columns]
                    self.execute_query(query, values)
                    
            else:
                print(f"❌ Unsupported format: {format}")
                return False
                
            print(f"✅ Data imported from {input_file} to table '{table}'")
            print(f"Records imported: {len(data)}")
            return True
            
        except Exception as e:
            print(f"❌ Import failed: {e}")
            return False
            
    def _create_table_from_data(self, table_name, sample_row):
        """Create table based on sample data"""
        columns = []
        for key, value in sample_row.items():
            if isinstance(value, int):
                col_type = 'INTEGER'
            elif isinstance(value, float):
                col_type = 'REAL'
            else:
                col_type = 'TEXT'
            columns.append(f"{key} {col_type}")
            
        create_sql = f"CREATE TABLE IF NOT EXISTS {table_name} ({', '.join(columns)})"
        self.execute_query(create_sql)
        print(f"✅ Table '{table_name}' created")
        
    def optimize_database(self):
        """Perform database optimization"""
        print("🔧 Starting database optimization...")
        
        # Analyze database
        print("📊 Analyzing database...")
        self.execute_query("ANALYZE")
        
        # Update statistics
        print("📈 Updating statistics...")
        self.execute_query("PRAGMA optimize")
        
        # Vacuum database
        print("🧹 Vacuuming database...")
        original_size = os.path.getsize(self.db_path)
        self.execute_query("VACUUM")
        new_size = os.path.getsize(self.db_path)
        
        space_saved = original_size - new_size
        print(f"✅ Optimization complete")
        print(f"Original size: {original_size:,} bytes")
        print(f"New size: {new_size:,} bytes")
        print(f"Space saved: {space_saved:,} bytes ({(space_saved/original_size)*100:.1f}%)")
        
        return True
        
    def print_schema(self, detailed=False):
        """Print database schema information"""
        schema = self.get_schema_info()
        
        print(f"\n📊 DATABASE SCHEMA: {os.path.basename(self.db_path)}")
        print(f"{'='*60}")
        
        # Database info
        db_info = schema['database_info']
        print(f"📁 File: {db_info.get('file', 'N/A')}")
        print(f"💾 Size: {db_info.get('size_mb', 0)} MB ({db_info.get('size', 0):,} bytes)")
        
        # Tables
        if schema['tables']:
            print(f"\n📋 TABLES ({len(schema['tables'])})")
            print(f"{'-'*40}")
            
            for table_name, table_info in schema['tables'].items():
                print(f"\n🔹 {table_name}")
                print(f"   Rows: {table_info['row_count']:,}")
                print(f"   Columns: {len(table_info['columns'])}")
                
                if detailed:
                    print("   Column Details:")
                    for col in table_info['columns']:
                        pk_marker = " (PK)" if col['primary_key'] else ""
                        null_marker = " NOT NULL" if col['not_null'] else ""
                        default = f" DEFAULT {col['default_value']}" if col['default_value'] else ""
                        print(f"     • {col['name']}: {col['type']}{pk_marker}{null_marker}{default}")
                        
                    if table_info['indexes']:
                        print("   Indexes:")
                        for idx in table_info['indexes']:
                            unique = " (UNIQUE)" if idx['unique'] else ""
                            print(f"     • {idx['name']}: {', '.join(idx['columns'])}{unique}")
                            
                    if table_info['foreign_keys']:
                        print("   Foreign Keys:")
                        for fk in table_info['foreign_keys']:
                            print(f"     • {fk['column']} → {fk['references_table']}.{fk['references_column']}")
                            
        # Indexes
        if schema['indexes']:
            print(f"\n🔍 INDEXES ({len(schema['indexes'])})")
            print(f"{'-'*40}")
            for index_name, index_info in schema['indexes'].items():
                print(f"• {index_name} on {index_info['table']}")
                
        # Views
        if schema['views']:
            print(f"\n👁️  VIEWS ({len(schema['views'])})")
            print(f"{'-'*40}")
            for view_name in schema['views'].keys():
                print(f"• {view_name}")
                
        # Triggers
        if schema['triggers']:
            print(f"\n⚡ TRIGGERS ({len(schema['triggers'])})")
            print(f"{'-'*40}")
            for trigger_name, trigger_info in schema['triggers'].items():
                print(f"• {trigger_name} on {trigger_info['table']}")
                
    def print_performance_analysis(self):
        """Print performance analysis"""
        analysis = self.analyze_performance()
        
        print(f"\n⚡ PERFORMANCE ANALYSIS")
        print(f"{'='*50}")
        
        # Database stats
        if analysis['database_stats']:
            stats = analysis['database_stats']
            print(f"\n💾 Database Statistics:")
            print(f"   Total pages: {stats['total_pages']:,}")
            print(f"   Page size: {stats['page_size']:,} bytes")
            print(f"   Free pages: {stats['free_pages']:,}")
            print(f"   Fragmentation: {stats['fragmentation_percent']}%")
            print(f"   Database size: {stats['database_size']:,} bytes")
            print(f"   Free space: {stats['free_space']:,} bytes")
            
        # Table stats
        if analysis['table_stats']:
            print(f"\n📊 Table Statistics:")
            for table_name, stats in analysis['table_stats'].items():
                print(f"   {table_name}: {stats['row_count']:,} rows")
                
        # Recommendations
        if analysis['recommendations']:
            print(f"\n💡 Recommendations:")
            for i, rec in enumerate(analysis['recommendations'], 1):
                print(f"   {i}. {rec}")
        else:
            print(f"\n✅ No performance issues detected")

def main():
    parser = argparse.ArgumentParser(
        description="Advanced SQLite Database Manager",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python database_manager.py mydb.sqlite --schema
  python database_manager.py mydb.sqlite --query "SELECT * FROM users LIMIT 10"
  python database_manager.py mydb.sqlite --export users.json --table users
  python database_manager.py mydb.sqlite --backup mydb_backup.sqlite --compress
  python database_manager.py mydb.sqlite --import data.csv --table users --format csv
  python database_manager.py mydb.sqlite --optimize
  python database_manager.py mydb.sqlite --performance
        """
    )
    
    parser.add_argument('database', help='SQLite database file path')
    
    # Query operations
    parser.add_argument('--query', help='Execute SQL query')
    parser.add_argument('--file', help='Execute SQL from file')
    
    # Schema operations
    parser.add_argument('--schema', action='store_true', help='Show database schema')
    parser.add_argument('--detailed', action='store_true', help='Show detailed schema information')
    
    # Data operations
    parser.add_argument('--export', help='Export data to file')
    parser.add_argument('--import', dest='import_file', help='Import data from file')
    parser.add_argument('--table', help='Table name for import/export')
    parser.add_argument('--format', choices=['json', 'csv', 'sql'], default='json',
                       help='Data format for import/export (default: json)')
    parser.add_argument('--create-table', action='store_true',
                       help='Create table automatically during import')
    
    # Backup operations
    parser.add_argument('--backup', help='Create database backup')
    parser.add_argument('--restore', help='Restore database from backup')
    parser.add_argument('--compress', action='store_true', help='Compress backup')
    
    # Maintenance operations
    parser.add_argument('--optimize', action='store_true', help='Optimize database')
    parser.add_argument('--performance', action='store_true', help='Show performance analysis')
    
    # Output options
    parser.add_argument('--output', help='Output file for query results')
    parser.add_argument('--quiet', action='store_true', help='Minimal output')
    
    args = parser.parse_args()
    
    # Check if database exists for operations that require it
    if not os.path.exists(args.database) and not args.import_file:
        print(f"❌ Database file not found: {args.database}")
        print("Use --import to create a new database with data")
        sys.exit(1)
        
    # Initialize database manager
    with DatabaseManager(args.database) as db:
        if not db.connection:
            sys.exit(1)
            
        try:
            # Schema operations
            if args.schema:
                db.print_schema(detailed=args.detailed)
                
            # Performance analysis
            elif args.performance:
                db.print_performance_analysis()
                
            # Query operations
            elif args.query:
                if not args.quiet:
                    print(f"🔍 Executing query: {args.query[:50]}...")
                    
                results = db.execute_query(args.query)
                
                if results is not None:
                    if isinstance(results, list) and results:
                        # SELECT query results
                        if args.output:
                            # Export results
                            format_ext = os.path.splitext(args.output)[1].lower()
                            if format_ext == '.json':
                                export_format = 'json'
                            elif format_ext == '.csv':
                                export_format = 'csv'
                            else:
                                export_format = args.format
                                
                            json_data = [dict(row) for row in results]
                            
                            if export_format == 'json':
                                with open(args.output, 'w', encoding='utf-8') as f:
                                    json.dump(json_data, f, indent=2, default=str)
                            elif export_format == 'csv':
                                with open(args.output, 'w', newline='', encoding='utf-8') as f:
                                    if json_data:
                                        writer = csv.DictWriter(f, fieldnames=json_data[0].keys())
                                        writer.writeheader()
                                        writer.writerows(json_data)
                                        
                            print(f"✅ Results exported to {args.output}")
                        else:
                            # Print results to console
                            if not args.quiet:
                                print(f"\n📋 Query Results ({len(results)} rows):")
                                print("-" * 50)
                                
                            for i, row in enumerate(results[:20]):  # Limit to first 20 rows
                                if i == 0:
                                    # Print headers
                                    headers = list(row.keys())
                                    print(" | ".join(f"{h:15}" for h in headers))
                                    print("-" * (len(headers) * 18))
                                    
                                # Print row data
                                values = [str(row[col])[:15] for col in row.keys()]
                                print(" | ".join(f"{v:15}" for v in values))
                                
                            if len(results) > 20:
                                print(f"... and {len(results) - 20} more rows")
                                
                    elif isinstance(results, int):
                        # INSERT/UPDATE/DELETE results
                        print(f"✅ Query executed successfully. Rows affected: {results}")
                    else:
                        print("✅ Query executed successfully")
                        
            # File execution
            elif args.file:
                if not os.path.exists(args.file):
                    print(f"❌ SQL file not found: {args.file}")
                    sys.exit(1)
                    
                with open(args.file, 'r', encoding='utf-8') as f:
                    sql_content = f.read()
                    
                # Split and execute multiple statements
                statements = [stmt.strip() for stmt in sql_content.split(';') if stmt.strip()]
                
                for i, stmt in enumerate(statements, 1):
                    if not args.quiet:
                        print(f"[{i}/{len(statements)}] Executing: {stmt[:50]}...")
                    result = db.execute_query(stmt)
                    if result is None:
                        print(f"❌ Statement {i} failed")
                        break
                        
                print(f"✅ Executed {len(statements)} statements from {args.file}")
                
            # Export operations
            elif args.export:
                if not args.table:
                    print("❌ Table name required for export (--table)")
                    sys.exit(1)
                    
                db.export_data(args.export, args.format, args.table)
                
            # Import operations
            elif args.import_file:
                if not args.table:
                    print("❌ Table name required for import (--table)")
                    sys.exit(1)
                    
                if not os.path.exists(args.import_file):
                    print(f"❌ Import file not found: {args.import_file}")
                    sys.exit(1)
                    
                db.import_data(args.import_file, args.table, args.format, args.create_table)
                
            # Backup operations
            elif args.backup:
                db.backup_database(args.backup, args.compress)
                
            # Restore operations
            elif args.restore:
                if not os.path.exists(args.restore):
                    print(f"❌ Backup file not found: {args.restore}")
                    sys.exit(1)
                    
                db.restore_database(args.restore)
                
            # Optimization
            elif args.optimize:
                db.optimize_database()
                
            else:
                # Default: show basic info
                if not args.quiet:
                    print(f"📊 Database: {os.path.basename(args.database)}")
                    schema = db.get_schema_info()
                    print(f"Tables: {len(schema['tables'])}")
                    print(f"Indexes: {len(schema['indexes'])}")
                    print(f"Views: {len(schema['views'])}")
                    print(f"Triggers: {len(schema['triggers'])}")
                    print("\nUse --schema for detailed schema information")
                    print("Use --help for all available options")
                    
        except KeyboardInterrupt:
            print("\n⏹️  Operation interrupted by user")
            sys.exit(1)
        except Exception as e:
            print(f"❌ Operation failed: {e}")
            sys.exit(1)

if __name__ == '__main__':
    main()