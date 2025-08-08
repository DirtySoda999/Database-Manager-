# Advanced Database Manager

## What It Is
A comprehensive SQLite database management tool that provides query execution, schema analysis, data import/export, backup/restore capabilities, and performance optimization. Perfect for database administrators, developers, and data analysts working with SQLite databases.

## What It Can Do
* **Query Execution**: Run SQL queries with formatted output
* **Schema Analysis**: Detailed database structure inspection
* **Data Import/Export**: Support for JSON, CSV, and SQL formats
* **Backup & Restore**: Database backup with compression options
* **Performance Analysis**: Database optimization and fragmentation analysis
* **Batch Operations**: Execute multiple SQL statements from files
* **Table Management**: Automatic table creation from data
* **Index Analysis**: Index usage and optimization recommendations
* **Foreign Key Analysis**: Relationship mapping and validation
* **Statistics Generation**: Comprehensive database statistics

## How To Use

### Basic Database Operations
```bash
# Show database overview
python database_manager.py mydb.sqlite

# Display detailed schema
python database_manager.py mydb.sqlite --schema --detailed

# Execute a simple query
python database_manager.py mydb.sqlite --query "SELECT * FROM users LIMIT 10"

# Execute SQL from file
python database_manager.py mydb.sqlite --file queries.sql
```

### Data Export
```bash
# Export table to JSON
python database_manager.py mydb.sqlite --export users.json --table users

# Export table to CSV
python database_manager.py mydb.sqlite --export users.csv --table users --format csv

# Export table to SQL INSERT statements
python database_manager.py mydb.sqlite --export users.sql --table users --format sql

# Export query results
python database_manager.py mydb.sqlite --query "SELECT * FROM users WHERE active=1" --output active_users.json
```

### Data Import
```bash
# Import JSON data
python database_manager.py mydb.sqlite --import data.json --table users --format json

# Import CSV data
python database_manager.py mydb.sqlite --import data.csv --table users --format csv

# Import with automatic table creation
python database_manager.py mydb.sqlite --import data.json --table new_table --create-table
```

### Backup & Restore
```bash
# Create backup
python database_manager.py mydb.sqlite --backup mydb_backup.sqlite

# Create compressed backup
python database_manager.py mydb.sqlite --backup mydb_backup.sqlite.gz --compress

# Restore from backup
python database_manager.py mydb.sqlite --restore mydb_backup.sqlite
```

### Performance & Maintenance
```bash
# Analyze performance
python database_manager.py mydb.sqlite --performance

# Optimize database
python database_manager.py mydb.sqlite --optimize

# Quiet mode for scripts
python database_manager.py mydb.sqlite --optimize --quiet
```

## Requirements
* Python 3.6+
* No additional dependencies (uses only standard library)

## Example Output

### Schema Analysis
```
📊 DATABASE SCHEMA: myapp.sqlite
============================================================
📁 File: /path/to/myapp.sqlite
💾 Size: 15.3 MB (16,048,576 bytes)

📋 TABLES (5)
----------------------------------------

🔹 users
   Rows: 10,247
   Columns: 8
   Column Details:
     • id: INTEGER (PK) NOT NULL
     • username: TEXT NOT NULL
     • email: TEXT NOT NULL
     • password_hash: TEXT NOT NULL
     • created_at: TEXT DEFAULT CURRENT_TIMESTAMP
     • updated_at: TEXT
     • active: INTEGER DEFAULT 1
     • role: TEXT DEFAULT 'user'
   Indexes:
     • idx_users_email: email (UNIQUE)
     • idx_users_username: username (UNIQUE)
     • idx_users_active: active

🔹 posts
   Rows: 45,892
   Columns: 6
   Foreign Keys:
     • user_id → users.id

🔍 INDEXES (8)
----------------------------------------
• idx_users_email on users
• idx_users_username on users
• idx_posts_user_id on posts
• idx_posts_created_at on posts

👁️  VIEWS (2)
----------------------------------------
• active_users
• recent_posts
```

### Performance Analysis
```
⚡ PERFORMANCE ANALYSIS
==================================================

💾 Database Statistics:
   Total pages: 3,892
   Page size: 4,096 bytes
   Free pages: 234
   Fragmentation: 6.0%
   Database size: 15,941,632 bytes
   Free space: 958,464 bytes

📊 Table Statistics:
   users: 10,247 rows
   posts: 45,892 rows
   comments: 128,456 rows
   categories: 25 rows
   tags: 156 rows

💡 Recommendations:
   1. Table 'logs' has no primary key and 50,000 rows. Consider adding a primary key.
   2. Consider running VACUUM to reclaim 958,464 bytes of free space.
```

### Query Results
```
🔍 Executing query: SELECT username, email, created_at FROM users...

📋 Query Results (10 rows):
--------------------------------------------------
username        | email           | created_at     
------------------------------------------------------------------
john_doe        | john@example.com| 2024-01-15 10:30:45
jane_smith      | jane@example.com| 2024-01-15 11:15:22
bob_wilson      | bob@example.com | 2024-01-15 12:45:18
...
```

## Features

### Query Execution
* **Interactive Queries**: Execute SQL queries with formatted output
* **Batch Processing**: Run multiple queries from SQL files
* **Result Export**: Save query results to JSON, CSV formats
* **Error Handling**: Detailed error messages for failed queries
* **Large Result Handling**: Pagination for large result sets

### Schema Analysis
* **Table Structure**: Column types, constraints, defaults
* **Index Information**: Index names, columns, uniqueness
* **Foreign Keys**: Relationship mapping and constraints
* **Triggers**: Database trigger information
* **Views**: Virtual table definitions
* **Statistics**: Row counts and size estimates

### Data Import/Export
* **Multiple Formats**: JSON, CSV, SQL INSERT statements
* **Automatic Detection**: Smart format detection from file extensions
* **Table Creation**: Automatic table creation from data structure
* **Data Validation**: Type checking and constraint validation
* **Batch Processing**: Efficient handling of large datasets

### Backup & Restore
* **Full Backups**: Complete database file copying
* **Compression**: Gzip compression for space savings
* **Integrity Checks**: Backup validation and verification
* **Incremental Options**: Support for incremental backup strategies
* **Cross-Platform**: Works across different operating systems

### Performance Optimization
* **VACUUM Operations**: Database defragmentation
* **ANALYZE Commands**: Statistics updates for query optimization
* **Index Analysis**: Index usage and effectiveness
* **Fragmentation Detection**: Free space and fragmentation analysis
* **Optimization Recommendations**: Automated performance suggestions

## Command Line Options

### Basic Operations
```
database                Database file path (required)
--query QUERY          Execute SQL query
--file FILE            Execute SQL from file
--schema               Show database schema
--detailed             Show detailed schema information
```

### Data Operations
```
--export FILE          Export data to file
--import FILE          Import data from file
--table TABLE          Table name for import/export
--format FORMAT        Data format: json, csv, sql (default: json)
--create-table         Create table automatically during import
```

### Backup Operations
```
--backup FILE          Create database backup
--restore FILE         Restore database from backup
--compress             Compress backup with gzip
```

### Maintenance Operations
```
--optimize             Optimize database (VACUUM + ANALYZE)
--performance          Show performance analysis
```

### Output Options
```
--output FILE          Output file for query results
--quiet                Minimal output for scripts
```

## Use Cases

### Database Administration
* **Schema Management**: Analyze and document database structure
* **Performance Monitoring**: Track database performance metrics
* **Backup Management**: Automated backup and restore procedures
* **Maintenance Tasks**: Regular optimization and cleanup

### Data Analysis
* **Data Exploration**: Interactive query execution and analysis
* **Report Generation**: Export data for reporting tools
* **Data Migration**: Import/export data between systems
* **Quality Assurance**: Data validation and integrity checks

### Development Support
* **Database Debugging**: Analyze query performance and results
* **Schema Evolution**: Track database structure changes
* **Test Data Management**: Import/export test datasets
* **Development Workflows**: Automated database operations

### Data Integration
* **ETL Processes**: Extract, transform, and load data
* **Data Synchronization**: Keep databases in sync
* **Format Conversion**: Convert between different data formats
* **API Integration**: Prepare data for API consumption

## Advanced Examples

### Complex Query Analysis
```bash
# Analyze user engagement with detailed output
python database_manager.py analytics.sqlite --query "
SELECT 
    u.username,
    COUNT(p.id) as post_count,
    COUNT(c.id) as comment_count,
    MAX(p.created_at) as last_post
FROM users u
LEFT JOIN posts p ON u.id = p.user_id
LEFT JOIN comments c ON u.id = c.user_id
WHERE u.active = 1
GROUP BY u.id, u.username
ORDER BY post_count DESC
LIMIT 20
" --output top_users.json
```

### Batch Data Processing
```bash
# Execute multiple maintenance queries
cat > maintenance.sql << EOF
DELETE FROM logs WHERE created_at < date('now', '-30 days');
UPDATE users SET last_seen = CURRENT_TIMESTAMP WHERE active = 1;
INSERT INTO stats (date, user_count) SELECT date('now'), COUNT(*) FROM users;
EOF

python database_manager.py mydb.sqlite --file maintenance.sql
```

### Data Migration Workflow
```bash
# Export from source database
python database_manager.py source.sqlite --export users.json --table users
python database_manager.py source.sqlite --export posts.json --table posts

# Import to target database
python database_manager.py target.sqlite --import users.json --table users --create-table
python database_manager.py target.sqlite --import posts.json --table posts --create-table
```

### Automated Backup Script
```bash
#!/bin/bash
# Daily backup script
DATE=$(date +%Y%m%d)
BACKUP_DIR="/backups/database"

# Create compressed backup
python database_manager.py production.sqlite \
  --backup "$BACKUP_DIR/production_$DATE.sqlite.gz" \
  --compress --quiet

# Verify backup
if [ $? -eq 0 ]; then
    echo "Backup successful: production_$DATE.sqlite.gz"
    # Clean old backups (keep 30 days)
    find $BACKUP_DIR -name "production_*.sqlite.gz" -mtime +30 -delete
else
    echo "Backup failed!"
    exit 1
fi
```

### Performance Monitoring
```bash
# Generate performance report
python database_manager.py mydb.sqlite --performance > performance_report.txt

# Optimize if fragmentation is high
python database_manager.py mydb.sqlite --optimize --quiet

# Verify optimization results
python database_manager.py mydb.sqlite --performance
```

## Data Format Examples

### JSON Export Format
```json
[
  {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "created_at": "2024-01-15 10:30:45",
    "active": 1
  },
  {
    "id": 2,
    "username": "jane_smith",
    "email": "jane@example.com",
    "created_at": "2024-01-15 11:15:22",
    "active": 1
  }
]
```

### CSV Export Format
```csv
id,username,email,created_at,active
1,john_doe,john@example.com,2024-01-15 10:30:45,1
2,jane_smith,jane@example.com,2024-01-15 11:15:22,1
```

### SQL Export Format
```sql
-- Data export for table: users
-- Generated: 2024-01-15 14:30:45.123456

INSERT INTO users (id, username, email, created_at, active) VALUES (1, 'john_doe', 'john@example.com', '2024-01-15 10:30:45', 1);
INSERT INTO users (id, username, email, created_at, active) VALUES (2, 'jane_smith', 'jane@example.com', '2024-01-15 11:15:22', 1);
```

## Performance Tips

### Query Optimization
* Use indexes on frequently queried columns
* Limit result sets with LIMIT clauses
* Use EXPLAIN QUERY PLAN to analyze query performance
* Avoid SELECT * in production queries

### Database Maintenance
* Run VACUUM regularly to reclaim space
* Update statistics with ANALYZE after bulk changes
* Monitor fragmentation levels
* Use appropriate page sizes for your workload

### Import/Export Efficiency
* Use transactions for bulk imports
* Consider batch sizes for large datasets
* Use appropriate data types to minimize storage
* Validate data before importing

### Backup Strategies
* Schedule regular automated backups
* Use compression for storage efficiency
* Test restore procedures regularly
* Keep multiple backup generations

## Troubleshooting

### Common Issues

**"Database is locked"**
* Close other applications using the database
* Check for long-running transactions
* Ensure proper connection cleanup

**"No such table"**
* Verify table name spelling and case
* Check if table exists with --schema
* Ensure database file is correct

**"Import failed"**
* Verify file format and structure
* Check data types and constraints
* Use --create-table for new tables
* Validate JSON/CSV format

**"Out of memory"**
* Process large datasets in smaller batches
* Use streaming for very large files
* Increase system memory if possible
* Consider using --quiet mode

**"Permission denied"**
* Check file permissions
* Ensure write access to database directory
* Run with appropriate user privileges

### Error Codes
* **0**: Success
* **1**: General error (file not found, permission denied, etc.)
* **SQL errors**: Specific SQLite error messages

### Best Practices

**Before Operations**
* Always backup before major changes
* Test queries on sample data first
* Verify file paths and permissions
* Check available disk space

**During Operations**
* Monitor progress for large operations
* Use --quiet mode for automated scripts
* Handle interruptions gracefully
* Log operations for audit trails

**After Operations**
* Verify results and data integrity
* Clean up temporary files
* Update documentation
* Monitor performance impact

## Security Considerations

* **File Permissions**: Ensure appropriate database file permissions
* **SQL Injection**: Validate input when building dynamic queries
* **Backup Security**: Protect backup files with appropriate permissions
* **Data Privacy**: Be mindful of sensitive data in exports
* **Access Control**: Implement proper database access controls

This tool provides powerful database management capabilities while maintaining simplicity and reliability for both interactive use and automation scenarios.