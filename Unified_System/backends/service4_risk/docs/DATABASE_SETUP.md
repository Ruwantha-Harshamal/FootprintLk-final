# PostgreSQL Setup Guide for Privacy Risk Analyzer

## Quick Setup (Windows)

### Step 1: Download PostgreSQL
1. Visit: https://www.postgresql.org/download/windows/
2. Download the latest installer (PostgreSQL 16+)
3. Run the installer

### Step 2: Installation
During installation:
- **Password**: Remember this! (e.g., `postgres123`)
- **Port**: Keep default `5432`
- **Locale**: Keep default
- **Stack Builder**: Skip (not needed)

### Step 3: Create Database
Open **SQL Shell (psql)** from Start Menu:

```sql
-- Login (press Enter for defaults, enter your password when prompted)
Server [localhost]:
Database [postgres]:
Port [5432]:
Username [postgres]:
Password: <your_password>

-- Create database
CREATE DATABASE privacy_risk_db;

-- Connect to it
\c privacy_risk_db

-- Create tables
\i 'E:/machine l/Privacy_Risk_Analyzer/database/schema.sql'

-- Verify tables created
\dt

-- Exit
\q
```

### Step 4: Update Database Configuration
Edit `src/database/db_manager.py` line 18:
```python
password: str = 'your_password_here'  # Change this!
```

Or use environment variable:
```bash
# Create .env file
echo "DB_PASSWORD=your_password" >> .env
```

### Step 5: Test Connection
```bash
python src/database/db_manager.py
```

Expected output:
```
✅ Database connected!
📋 Creating database tables...
✅ Tables created successfully
📊 Database Statistics:
   total_breaches: 0
```

### Step 6: Migrate Existing Data
```bash
python scripts/migrate_to_database.py
```

This will:
- Load all JSON files from `data/raw/`
- Insert 926+ breaches into PostgreSQL
- Show statistics

## Alternative: Use Docker (Advanced)

```bash
# Run PostgreSQL in Docker
docker run --name privacy_postgres -e POSTGRES_PASSWORD=postgres -e POSTGRES_DB=privacy_risk_db -p 5432:5432 -d postgres:16

# Create tables
docker exec -i privacy_postgres psql -U postgres -d privacy_risk_db < database/schema.sql
```

## Troubleshooting

### Cannot connect to database
- Check PostgreSQL service is running:
  - Windows: Services → postgresql-x64-16 → Start
- Verify port 5432 is not blocked by firewall
- Test connection: `psql -U postgres -h localhost`

### Permission denied
- Make sure you're using the correct password
- Run pgAdmin as Administrator

### Tables already exist
- This is OK! The schema uses `CREATE TABLE IF NOT EXISTS`
- Drop all tables: `DROP SCHEMA public CASCADE; CREATE SCHEMA public;`

## Next Steps

After database is set up:

1. **Migrate data**: `python scripts/migrate_to_database.py`
2. **Search personal data**: `python src/search/personal_search.py`
3. **Bulk Excel processing**: `python src/search/bulk_processor.py sample.xlsx`

## Database Schema Overview

### Tables Created:
- `breaches` - Breach metadata (926+ records)
- `leaked_credentials` - Individual credential leaks
- `search_queries` - Search audit log
- `personal_reports` - Generated reports
- `bulk_uploads` - Excel upload tracking
- `pii_extraction_cache` - Performance cache

### Views:
- `high_risk_breaches` - Breaches with risk_score >= 80
- `recent_breaches` - Last 12 months
- `search_statistics` - Daily search metrics

## Security Notes

⚠️ **IMPORTANT**:
- Never commit database passwords to Git
- Use environment variables for credentials
- Enable SSL for production: `sslmode=require`
- Rotate passwords regularly
- Backup database weekly: `pg_dump privacy_risk_db > backup.sql`
