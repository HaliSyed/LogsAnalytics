#
# Copyright (c) 2023 Salesforce.com, inc.
# All rights reserved.
# SPDX-License-Identifier: BSD-3-Clause
# For full license text, see the LICENSE file in the repo root or https://opensource.org/licenses/BSD-3-Clause
#
#
"""
Credential Manager for storing and retrieving encrypted database credentials.

This module provides functionality to:
- Save database credentials securely (encrypted)
- Retrieve saved credentials by name
- List all saved credentials
- Delete credentials
- Test database connections with saved credentials
"""

import json
import logging
from pathlib import Path
from typing import Optional, Dict, List, Any, Tuple
from datetime import datetime

from logai.utils.encryption import CredentialEncryptor, get_credential_encryptor

logger = logging.getLogger(__name__)


class CredentialManager:
    """
    Manages storage and retrieval of encrypted database credentials.
    
    Credentials are stored in a JSON file with encrypted values. Filenames
    and connection names are kept in plaintext for easy identification.
    
    Storage location: ~/.logai/credentials/
    
    Example:
        >>> cred_manager = CredentialManager()
        >>> cred_manager.save_credentials('prod_db', {
        ...     'username': 'admin',
        ...     'password': 'secret',
        ...     'host': 'prod.example.com',
        ...     'port': '5432',
        ...     'database_type': 'postgresql'
        ... })
        >>> creds = cred_manager.get_credentials('prod_db')
        >>> all_creds = cred_manager.list_credentials()
    """
    
    def __init__(self, storage_dir: Optional[str] = None):
        """
        Initialize the CredentialManager.
        
        :param storage_dir: Directory to store encrypted credentials.
                           If None, uses ~/.logai/credentials/
        """
        if storage_dir is None:
            storage_dir = str(Path.home() / ".logai" / "credentials")
        
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        
        self.encryptor = get_credential_encryptor()
        logger.debug(f"CredentialManager initialized with storage: {self.storage_dir}")
    
    def _get_credential_path(self, name: str) -> Path:
        """
        Get the file path for a credential by name.
        
        :param name: Credential name
        :return: Path object for the credential file
        """
        # Sanitize the name to use as filename
        safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in name)
        return self.storage_dir / f"{safe_name}.json"
    
    def save_credentials(
        self,
        name: str,
        credentials: Dict[str, str],
        overwrite: bool = False
    ) -> bool:
        """
        Save credentials with encryption.
        
        :param name: Friendly name for the credential set (e.g., 'prod_db', 'test_mysql')
        :param credentials: Dictionary with keys: username, password, host, port, database_type
        :param overwrite: If True, overwrite existing credentials with same name
        :return: True if successful, False otherwise
        :raises ValueError: If credentials are invalid
        :raises IOError: If file cannot be written
        """
        # Validate credentials
        if not self.encryptor.validate_credentials(credentials):
            raise ValueError("Invalid credentials: missing required fields")
        
        cred_path = self._get_credential_path(name)
        
        # Check if already exists
        if cred_path.exists() and not overwrite:
            logger.warning(f"Credentials '{name}' already exist. Use overwrite=True to replace.")
            raise ValueError(f"Credentials '{name}' already exist. Use overwrite=True to replace.")
        
        try:
            # Encrypt credentials
            encrypted_creds = self.encryptor.encrypt_credentials(credentials)
            
            # Add metadata
            data = {
                'name': name,
                'credentials': encrypted_creds,
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat(),
            }
            
            # Save to file
            with open(cred_path, 'w') as f:
                json.dump(data, f, indent=2)
            
            # Set restrictive permissions
            cred_path.chmod(0o600)
            
            logger.info(f"Credentials '{name}' saved successfully")
            return True
        
        except Exception as e:
            logger.error(f"Failed to save credentials '{name}': {e}")
            raise IOError(f"Failed to save credentials: {e}")
    
    def get_credentials(self, name: str) -> Dict[str, str]:
        """
        Retrieve and decrypt credentials by name.
        
        :param name: Credential name to retrieve
        :return: Dictionary with decrypted credentials
        :raises FileNotFoundError: If credentials don't exist
        :raises RuntimeError: If decryption fails
        """
        cred_path = self._get_credential_path(name)
        
        if not cred_path.exists():
            raise FileNotFoundError(f"Credentials '{name}' not found")
        
        try:
            with open(cred_path, 'r') as f:
                data = json.load(f)
            
            # Decrypt credentials
            decrypted = self.encryptor.decrypt_credentials(data['credentials'])
            logger.debug(f"Credentials '{name}' retrieved and decrypted")
            return decrypted
        
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse credentials file for '{name}': {e}")
            raise RuntimeError(f"Corrupted credentials file: {e}")
        except Exception as e:
            logger.error(f"Failed to retrieve credentials '{name}': {e}")
            raise RuntimeError(f"Failed to retrieve credentials: {e}")
    
    def get_credentials_masked(self, name: str) -> Dict[str, str]:
        """
        Retrieve credentials with password masked.
        
        Useful for displaying credentials in UI without exposing full password.
        
        :param name: Credential name to retrieve
        :return: Dictionary with password masked as '••••••••'
        """
        credentials = self.get_credentials(name)
        credentials_copy = credentials.copy()
        
        if 'password' in credentials_copy:
            # Show only first and last character
            password = credentials_copy['password']
            if len(password) > 2:
                credentials_copy['password'] = f"{password[0]}••••••{password[-1]}"
            else:
                credentials_copy['password'] = "••••••••"
        
        return credentials_copy
    
    def list_credentials(self) -> List[Dict[str, Any]]:
        """
        List all saved credentials (without decrypting them).
        
        :return: List of dicts with name, created_at, updated_at for each credential
        """
        credentials_list = []
        
        try:
            for cred_file in self.storage_dir.glob("*.json"):
                try:
                    with open(cred_file, 'r') as f:
                        data = json.load(f)
                    
                    credentials_list.append({
                        'name': data.get('name', cred_file.stem),
                        'created_at': data.get('created_at'),
                        'updated_at': data.get('updated_at'),
                        'database_type': self._get_database_type(data),
                    })
                except Exception as e:
                    logger.warning(f"Failed to read {cred_file}: {e}")
            
            logger.debug(f"Found {len(credentials_list)} credentials")
            return credentials_list
        
        except Exception as e:
            logger.error(f"Failed to list credentials: {e}")
            return []
    
    def _get_database_type(self, data: Dict) -> Optional[str]:
        """Extract database type from credential data."""
        try:
            if 'credentials' in data and isinstance(data['credentials'], dict):
                return data['credentials'].get('database_type', 'unknown')
        except Exception:
            pass
        return None
    
    def delete_credentials(self, name: str) -> bool:
        """
        Delete saved credentials.
        
        :param name: Credential name to delete
        :return: True if deleted, False if not found
        """
        cred_path = self._get_credential_path(name)
        
        if not cred_path.exists():
            logger.warning(f"Credentials '{name}' not found for deletion")
            return False
        
        try:
            cred_path.unlink()
            logger.info(f"Credentials '{name}' deleted successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to delete credentials '{name}': {e}")
            raise IOError(f"Failed to delete credentials: {e}")
    
    def credential_exists(self, name: str) -> bool:
        """
        Check if credentials exist.
        
        :param name: Credential name to check
        :return: True if credentials exist, False otherwise
        """
        return self._get_credential_path(name).exists()

    def test_connection(self, credentials: Dict[str, str], timeout: int = 5) -> Tuple[bool, str]:
        """
        Test a database connection with the provided credentials.

        Attempts a lightweight connection to the target database and returns
        a tuple (success: bool, message: str). This method performs lazy
        imports of DB drivers to avoid hard dependencies at import time.

        Supported database types (case-insensitive):
        - postgresql / postgres
        - mysql
        - mongodb
        - cassandra

        :param credentials: dict with keys: username, password, host, port, database_type
        :param timeout: connection timeout in seconds
        :return: (True, message) if successful, (False, error_message) otherwise
        """
        db_type = (credentials.get('database_type') or '').lower()
        host = credentials.get('host')
        port = credentials.get('port')
        username = credentials.get('username')
        password = credentials.get('password')

        try:
            if db_type in ('postgres', 'postgresql'):
                try:
                    import psycopg2
                except Exception:
                    return False, "psycopg2 not installed"
                conn = psycopg2.connect(
                    host=host, port=int(port), user=username, password=password, connect_timeout=timeout
                )
                conn.close()
                return True, "Postgres connection successful"

            if db_type in ('mysql', 'mysql2'):
                try:
                    import mysql.connector
                except Exception:
                    return False, "mysql-connector-python not installed"
                conn = mysql.connector.connect(host=host, port=int(port), user=username, password=password, connection_timeout=timeout)
                conn.close()
                return True, "MySQL connection successful"

            if db_type in ('mongodb', 'mongo'):
                try:
                    from pymongo import MongoClient
                except Exception:
                    return False, "pymongo not installed"
                client = MongoClient(host=host, port=int(port), serverSelectionTimeoutMS=timeout * 1000)
                # server_info or ping will raise if cannot connect
                client.admin.command('ping')
                client.close()
                return True, "MongoDB connection successful"

            if db_type in ('cassandra',):
                try:
                    from cassandra.cluster import Cluster
                except Exception:
                    return False, "cassandra-driver not installed"
                cluster = Cluster([host], port=int(port))
                session = cluster.connect()
                session.shutdown()
                cluster.shutdown()
                return True, "Cassandra connection successful"

            return False, f"Unsupported database type: {db_type}"

        except Exception as e:
            return False, str(e)


# Singleton instance for application-wide use
_credential_manager = None


def get_credential_manager(storage_dir: Optional[str] = None) -> CredentialManager:
    """
    Get or create a global CredentialManager instance.
    
    :param storage_dir: Storage directory (only used on first call)
    :return: CredentialManager instance
    """
    global _credential_manager
    if _credential_manager is None:
        _credential_manager = CredentialManager(storage_dir)
    return _credential_manager
