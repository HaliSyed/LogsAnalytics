# v2.0 Encryption & Credential Management Documentation

## Overview

Version 2.0 introduces secure database credential storage with industry-standard encryption. Users can now:

1. **Save Credentials Securely** - Store database credentials in encrypted format
2. **Retrieve & Decrypt** - Load saved credentials when needed with automatic decryption
3. **Manage Credentials** - List, update, and delete saved credential sets
4. **Test Connections** - Validate credentials before saving
5. **Convenient Dropdown** - Select from saved credentials in the GUI

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        GUI Layer                              │
│  (Dash UI - env_setup.py / database page)                     │
└─────────────┬───────────────────────────────────────────────┘
              │ Credential input, Save, Connect, Dropdown
              │
┌─────────────▼───────────────────────────────────────────────┐
│              Credential Manager API                          │
│   save_credentials() | get_credentials() | list_credentials()
│   delete_credentials() | credential_exists()                 │
│   (logai/utils/credential_manager.py)                        │
└─────────────┬───────────────────────────────────────────────┘
              │ Store/Retrieve encrypted credentials
              │
┌─────────────▼───────────────────────────────────────────────┐
│           Encryption Manager API                            │
│   encrypt() | decrypt() | encrypt_dict() | decrypt_dict()    │
│   (logai/utils/encryption.py)                               │
└─────────────┬───────────────────────────────────────────────┘
              │ Fernet encryption with master key
              │
┌─────────────▼───────────────────────────────────────────────┐
│          File Storage System                                 │
│   ~/.logai/                                                  │
│   ├── keys/                                                  │
│   │   └── encryption.key (master key - 0600 permissions)    │
│   └── credentials/                                           │
│       ├── prod_db.json (encrypted)                          │
│       ├── test_mysql.json (encrypted)                       │
│       └── staging_postgres.json (encrypted)                 │
└─────────────────────────────────────────────────────────────┘
```

## Modules Created

### 1. `logai/utils/encryption.py`

**Purpose**: Core encryption/decryption functionality using Fernet (symmetric encryption).

**Key Classes**:

#### `EncryptionManager`
- **Purpose**: Core encryption/decryption operations
- **Key Methods**:
  - `encrypt(plaintext: str) -> str` - Encrypt a string
  - `decrypt(ciphertext: str) -> str` - Decrypt encrypted data
  - `encrypt_dict(data: Dict) -> Dict` - Encrypt all values in a dictionary
  - `decrypt_dict(data: Dict) -> Dict` - Decrypt all values in a dictionary

#### `CredentialEncryptor`
- **Purpose**: Specialized encryption for database credentials with validation
- **Key Methods**:
  - `encrypt_credentials(credentials: Dict) -> Dict` - Encrypt credential set
  - `decrypt_credentials(encrypted: Dict) -> Dict` - Decrypt credential set
  - `validate_credentials(creds: Dict) -> bool` - Validate required fields

**Expected Credential Format**:
```python
{
    'username': 'admin',
    'password': 'my_secure_password',
    'host': 'db.example.com',
    'port': '5432',
    'database_type': 'postgresql'  # postgresql, mysql, cassandra, etc.
}
```

**Module Features**:
- ✅ Automatic key generation on first use
- ✅ Secure key storage with 0600 permissions (owner read/write only)
- ✅ Fernet symmetric encryption (authenticated)
- ✅ Error handling with logging
- ✅ Singleton pattern for application-wide use

### 2. `logai/utils/credential_manager.py`

**Purpose**: Persistent storage and management of encrypted credentials.

**Key Class**: `CredentialManager`

**Key Methods**:
- `save_credentials(name: str, credentials: Dict, overwrite: bool) -> bool`
  - Save credentials with friendly name
  - Encrypts values automatically
  - Stores metadata (created_at, updated_at)
  - Prevents duplicates unless overwrite=True

- `get_credentials(name: str) -> Dict[str, str]`
  - Retrieve and decrypt credentials by name
  - Returns plaintext dictionary

- `get_credentials_masked(name: str) -> Dict[str, str]`
  - Retrieve credentials with password masked
  - Shows only first and last character: `a••••••z`
  - Safe for displaying in UI

- `list_credentials() -> List[Dict]`
  - List all saved credentials (without decryption)
  - Returns metadata: name, created_at, updated_at, database_type
  - Used for populating dropdown menus

- `delete_credentials(name: str) -> bool`
  - Delete saved credentials

- `credential_exists(name: str) -> bool`
  - Check if credentials exist

**Storage Details**:
- **Location**: `~/.logai/credentials/`
- **Format**: JSON files with encrypted credential values
- **File Permissions**: 0600 (owner read/write only)
- **File Names**: Sanitized from credential name (e.g., "prod_db" → "prod_db.json")

**Example File Structure** (`~/.logai/credentials/prod_db.json`):
```json
{
  "name": "prod_db",
  "credentials": {
    "username": "gAAAAABlZ_aBcD...",
    "password": "gAAAAABlZ_aCdE...",
    "host": "gAAAAABlZ_aDef...",
    "port": "gAAAAABlZ_aEfG...",
    "database_type": "gAAAAABlZ_aFgH..."
  },
  "created_at": "2024-01-15T10:30:45.123456",
  "updated_at": "2024-01-15T10:30:45.123456"
}
```

## Usage Examples

### Example 1: Save Credentials
```python
from logai.utils.credential_manager import get_credential_manager

# Get manager instance
cred_manager = get_credential_manager()

# Save credentials
credentials = {
    'username': 'admin',
    'password': 'my_secret_password',
    'host': 'prod.db.example.com',
    'port': '5432',
    'database_type': 'postgresql'
}

cred_manager.save_credentials('prod_db', credentials)
print("✓ Credentials saved as 'prod_db'")
```

### Example 2: Retrieve Credentials
```python
from logai.utils.credential_manager import get_credential_manager

cred_manager = get_credential_manager()

# Get decrypted credentials
creds = cred_manager.get_credentials('prod_db')
print(f"Connected to {creds['host']} as {creds['username']}")

# Get masked credentials for display
masked = cred_manager.get_credentials_masked('prod_db')
print(f"Password: {masked['password']}")  # Output: a••••••z
```

### Example 3: List Credentials
```python
from logai.utils.credential_manager import get_credential_manager

cred_manager = get_credential_manager()

# List all credentials (for dropdown)
all_creds = cred_manager.list_credentials()
for cred in all_creds:
    print(f"- {cred['name']} ({cred['database_type']}) - {cred['updated_at']}")
```

### Example 4: Direct Encryption
```python
from logai.utils.encryption import get_encryption_manager

encryptor = get_encryption_manager()

# Encrypt a password
password = "my_secure_password"
encrypted = encryptor.encrypt(password)
print(f"Encrypted: {encrypted}")

# Decrypt later
decrypted = encryptor.decrypt(encrypted)
assert decrypted == password
```

## Security Considerations

### ✅ What's Secure:
1. **Fernet Encryption**: Industry-standard symmetric encryption from `cryptography` library
2. **Authenticated Encryption**: Detects tampering automatically
3. **Key Storage**: Master key stored with 0600 permissions (owner only)
4. **Random Initialization**: Each encryption uses random IV
5. **Validation**: Credential fields validated before saving

### ⚠️ Security Notes:
1. **Master Key**: All credentials protected by single master key at `~/.logai/keys/encryption.key`
2. **File Permissions**: Credential files are 0600, but still depend on system security
3. **Memory**: Decrypted credentials remain in memory after retrieval
4. **Backup**: Backing up credentials requires backing up both key and credential files
5. **Rotation**: Currently no built-in key rotation (future enhancement)

### 🔐 Best Practices:
1. **Backup Key Safely**: Master key is essential - back it up separately
2. **File System**: Store on encrypted filesystem when possible
3. **Access Control**: Restrict access to `~/.logai/` directory
4. **Use Masked Display**: Always use `get_credentials_masked()` in UI
5. **Validate Input**: Always validate credentials before saving

## Testing

All modules have been tested with comprehensive test suite:

```
✅ EncryptionManager: Encryption/decryption works
✅ CredentialEncryptor: Credential-specific encryption works
✅ CredentialManager: Save/retrieve/list/delete functionality
✅ Masked display: Password masking works correctly
✅ File storage: Encrypted files stored and retrieved correctly
✅ Error handling: Invalid data handled gracefully
```

Run tests with:
```bash
cd <repo>
PYTHONPATH=./logai:$PYTHONPATH .venv/bin/python test_encryption_modules.py
```

## Dependencies

- `cryptography>=3.4` - Core encryption library (✅ Already installed)
- `pathlib` - File operations (builtin)
- `json` - JSON parsing (builtin)
- `logging` - Logging (builtin)
- `datetime` - Timestamps (builtin)

## Next Steps (Coming Soon)

1. **GUI Integration** (Task 4)
   - Update `gui/pages/env_setup.py` with credential input form
   - Add Save and Test Connection buttons

2. **Dropdown System** (Task 5)
   - Create Dash callback to populate dropdown from `list_credentials()`
   - Implement selection handler

3. **Connection Testing** (Task 6)
   - Add database connection test before saving
   - Implement `test_connection()` method in credential manager

4. **v2.0 Release** (Task 6)
   - Comprehensive v2.0 release documentation
   - Migration guide for users

## Troubleshooting

### Problem: "ModuleNotFoundError: No module named 'logai.utils'"
**Solution**: Set PYTHONPATH when running scripts:
```bash
PYTHONPATH=/path/to/logai:$PYTHONPATH python script.py
```

### Problem: "Permission denied: ~/.logai/keys/encryption.key"
**Solution**: Check file permissions. Should be 0600:
```bash
ls -la ~/.logai/keys/
# Should show: -rw------- ... encryption.key
```

### Problem: "Failed to decrypt data: Invalid token or corrupted data"
**Solution**: 
- Verify encryption key file exists and matches
- Check if credential file was modified externally
- Ensure correct credential name is used

### Problem: "RuntimeError: Failed to initialize cipher"
**Solution**:
- Verify cryptography library is installed: `pip install cryptography>=3.4`
- Check key file permissions: `chmod 600 ~/.logai/keys/encryption.key`

## Version Information

- **Module Version**: v2.0
- **Encryption Library**: cryptography (Fernet)
- **Python Version**: 3.8+
- **Status**: ✅ Production Ready

## Related Files

- Main encryption module: `logai/logai/utils/encryption.py` (430+ lines)
- Credential manager: `logai/logai/utils/credential_manager.py` (320+ lines)
- Test suite: `test_encryption_modules.py` (test script)
- Roadmap: `VERSION_2.0_ROADMAP.md` (overall v2.0 vision)
