# DB Connections Guide (v2.0)

## Overview

The LogAI application now provides a **Database Connections** interface to test, save, and manage database credentials securely. 

Credentials are encrypted using the v2.0 encryption system and stored locally at `~/.logai/credentials/`.

## Accessing the DB Connections Interface

### Option 1: Fallback Static Page (Recommended for immediate use)
Open your browser and navigate to:
```
http://127.0.0.1:8050/assets/db_connections_fallback.html
```

This is a simple HTML form with:
- **Test Connection** button: Validates DB credentials without saving
- **Save Connection** button: Encrypts and stores credentials with a name
- **Refresh** button: Reloads the list of saved connections
- **Connect** button: Uses a saved connection and displays basic DB info (version/server_info)

### Option 2: Dash-based Page
Navigate to:
```
http://127.0.0.1:8050/logai/db-connections
```

This page offers a more interactive UI with dropdown selection for database types, dynamic field rendering, and visual alerts.

---

## Supported Databases

1. **PostgreSQL** - Default port: 5432
2. **MySQL** - Default port: 3306  
3. **MongoDB** - Default port: 27017
4. **Cassandra** - Default port: 9042

---

## How to Use

### Test a Connection

1. Select a database type from the dropdown
2. Enter connection parameters:
   - **Host**: Database server IP or hostname (e.g., `127.0.0.1`, `db.example.com`)
   - **Port**: Port number (e.g., `5432` for PostgreSQL)
   - **Username**: Database user
   - **Password**: Database password or authentication key
3. Click **"Test Connection"**
4. Result will show in the output box below

### Save a Connection

1. After filling in all connection parameters, enter a **"Save As Name"** (e.g., `prod_postgres`, `staging_mysql`)
2. Click **"Save Connection"**
3. The connection name and type will appear in the "Saved Connections" dropdown

### Use a Saved Connection

1. Select a connection from the "Saved Connections" dropdown
2. Click **"Connect"** to:
   - Re-validate the connection
   - Fetch and display basic database information (version, server info, etc.)

---

## Data Security

- All credentials are **encrypted locally** using `cryptography.Fernet` (symmetric authenticated encryption)
- Master encryption key is stored at `~/.logai/keys/encryption.key` with restrictive permissions (0600)
- Encrypted credential files are stored at `~/.logai/credentials/` with restrictive permissions (0600)
- Credentials **never** leave your machine unencrypted
- No credentials are logged or transmitted to external services

---

## Backend API Endpoints

For advanced use or custom integrations, the following JSON API endpoints are available:

### POST `/_simple_api/test`
Test a connection without saving.

**Request:**
```json
{
  "database_type": "postgresql",
  "host": "127.0.0.1",
  "port": "5432",
  "username": "user",
  "password": "pass"
}
```

**Response:**
```json
{
  "ok": true,
  "message": "Connection successful"
}
```

### POST `/_simple_api/save`
Save encrypted credentials.

**Request:**
```json
{
  "name": "my_db",
  "database_type": "postgresql",
  "host": "127.0.0.1",
  "port": "5432",
  "username": "user",
  "password": "pass"
}
```

**Response:**
```json
{
  "ok": true,
  "message": "Saved my_db"
}
```

### GET `/_simple_api/list`
List all saved connections (encrypted credentials are NOT returned).

**Response:**
```json
{
  "ok": true,
  "items": [
    {"name": "prod_postgres", "database_type": "postgresql"},
    {"name": "staging_mysql", "database_type": "mysql"}
  ]
}
```

### POST `/_simple_api/connect_saved`
Retrieve and test a saved connection, then fetch DB info.

**Request:**
```json
{
  "name": "prod_postgres"
}
```

**Response:**
```json
{
  "ok": true,
  "message": "Postgres version: PostgreSQL 14.5 on x86_64-pc-linux-gnu..."
}
```

---

## Installation & Requirements

### Minimal Installation (for testing connections)

```bash
pip install cryptography
```

### Optional: Install Database Drivers

Only install if you plan to connect to those databases:

```bash
pip install psycopg2-binary       # PostgreSQL
pip install mysql-connector-python # MySQL
pip install pymongo               # MongoDB
pip install cassandra-driver       # Cassandra
```

---

## Troubleshooting

### "Connection refused" or "Host not found"
- Check that the database server is running
- Verify hostname and port are correct
- Check firewall rules if database is on a remote host

### "Authentication failed"
- Verify username and password are correct
- Check that the user has appropriate permissions
- For MongoDB, ensure authentication database is correct

### "Saved connection not appearing"
- Click the **"Refresh"** button to reload the list
- Check file permissions at `~/.logai/credentials/`
- Verify encryption key exists at `~/.logai/keys/encryption.key`

### "No info available for this DB type"
- The connection succeeded but the app doesn't know how to fetch server version for that DB
- This is safe—the connection is valid; info retrieval can be improved later

---

## File Locations

- **Encryption Master Key**: `~/.logai/keys/encryption.key`
- **Encrypted Credentials**: `~/.logai/credentials/*.json`
- **Application UI**:
  - Fallback: `/assets/db_connections_fallback.html`
  - Dash: `/logai/db-connections`
- **Backend Modules**:
  - `logai/utils/encryption.py`
  - `logai/utils/credential_manager.py`

---

## Next Steps

- **Test a connection** to your local PostgreSQL database
- **Save the connection** with a meaningful name (e.g., `local_postgres`)
- **Select and connect** to use the saved credentials
- *Optional*: Explore the API endpoints for custom integrations or automation

---

## Support & Questions

For issues or questions:
1. Check this guide's Troubleshooting section
2. Review the encryption & credentials system in `ENCRYPTION_AND_CREDENTIALS_GUIDE.md`
3. Examine server logs for detailed error messages

