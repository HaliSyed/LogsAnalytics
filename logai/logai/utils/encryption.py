#
# Copyright (c) 2023 Salesforce.com, inc.
# All rights reserved.
# SPDX-License-Identifier: BSD-3-Clause
# For full license text, see the LICENSE file in the repo root or https://opensource.org/licenses/BSD-3-Clause
#
#
"""
Encryption utilities for secure handling of database credentials.

This module provides encryption and decryption functionality for sensitive data
such as database credentials. Uses Fernet (symmetric encryption) from the 
cryptography library for secure, authenticated encryption.

Features:
- Encrypt sensitive data (passwords, API keys, etc.)
- Decrypt encrypted data
- Generate and manage encryption keys
- Safe key storage and retrieval
"""

import os
import json
import logging
from pathlib import Path
from typing import Optional, Dict, Any
from cryptography.fernet import Fernet, InvalidToken

logger = logging.getLogger(__name__)


class EncryptionManager:
    """
    Manages encryption and decryption of sensitive data.
    
    This class handles:
    - Key generation and storage
    - Encryption of plaintext data
    - Decryption of encrypted data
    - Safe key retrieval
    
    Example:
        >>> encryptor = EncryptionManager()
        >>> encrypted = encryptor.encrypt("my_password")
        >>> decrypted = encryptor.decrypt(encrypted)
        >>> assert decrypted == "my_password"
    """
    
    def __init__(self, key_path: Optional[str] = None):
        """
        Initialize the EncryptionManager.
        
        :param key_path: Path to store encryption key. If None, uses default location.
        """
        self.key_path = key_path or self._get_default_key_path()
        self.cipher = None
        self._initialize_cipher()
    
    @staticmethod
    def _get_default_key_path() -> str:
        """Get the default key storage path."""
        key_dir = Path.home() / ".logai" / "keys"
        key_dir.mkdir(parents=True, exist_ok=True)
        return str(key_dir / "encryption.key")
    
    def _initialize_cipher(self) -> None:
        """Initialize the cipher with the encryption key."""
        if not os.path.exists(self.key_path):
            logger.info(f"Creating new encryption key at {self.key_path}")
            self._generate_key()
        
        try:
            with open(self.key_path, 'rb') as key_file:
                key = key_file.read()
            self.cipher = Fernet(key)
            logger.debug("Cipher initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize cipher: {e}")
            raise RuntimeError(f"Failed to initialize encryption: {e}")
    
    def _generate_key(self) -> None:
        """Generate a new encryption key and save it."""
        key = Fernet.generate_key()
        os.makedirs(os.path.dirname(self.key_path), exist_ok=True)
        
        try:
            # Write with restrictive permissions (owner read/write only)
            with open(self.key_path, 'wb') as key_file:
                key_file.write(key)
            os.chmod(self.key_path, 0o600)  # Read/write for owner only
            logger.info("Encryption key generated successfully")
        except Exception as e:
            logger.error(f"Failed to generate encryption key: {e}")
            raise RuntimeError(f"Failed to generate encryption key: {e}")
    
    def encrypt(self, plaintext: str) -> str:
        """
        Encrypt plaintext data.
        
        :param plaintext: The data to encrypt
        :return: Base64-encoded encrypted data (can be safely stored)
        :raises RuntimeError: If encryption fails
        """
        try:
            if isinstance(plaintext, str):
                plaintext = plaintext.encode('utf-8')
            encrypted_bytes = self.cipher.encrypt(plaintext)
            # Return as string for easier storage/transmission
            return encrypted_bytes.decode('utf-8')
        except Exception as e:
            logger.error(f"Encryption failed: {e}")
            raise RuntimeError(f"Encryption failed: {e}")
    
    def decrypt(self, ciphertext: str) -> str:
        """
        Decrypt encrypted data.
        
        :param ciphertext: The encrypted data (as returned by encrypt())
        :return: Decrypted plaintext
        :raises RuntimeError: If decryption fails or data is corrupted
        """
        try:
            if isinstance(ciphertext, str):
                ciphertext = ciphertext.encode('utf-8')
            decrypted_bytes = self.cipher.decrypt(ciphertext)
            return decrypted_bytes.decode('utf-8')
        except InvalidToken:
            logger.error("Decryption failed: Invalid token or corrupted data")
            raise RuntimeError("Failed to decrypt data: Invalid token or corrupted data")
        except Exception as e:
            logger.error(f"Decryption failed: {e}")
            raise RuntimeError(f"Decryption failed: {e}")
    
    def encrypt_dict(self, data: Dict[str, Any]) -> Dict[str, str]:
        """
        Encrypt sensitive fields in a dictionary.
        
        Encrypts all values in the dictionary. Keys are kept in plaintext
        for reference purposes.
        
        :param data: Dictionary with plaintext values
        :return: Dictionary with encrypted values
        """
        encrypted_data = {}
        for key, value in data.items():
            if value is not None:
                encrypted_data[key] = self.encrypt(str(value))
            else:
                encrypted_data[key] = None
        return encrypted_data
    
    def decrypt_dict(self, data: Dict[str, str]) -> Dict[str, Any]:
        """
        Decrypt a dictionary with encrypted values.
        
        :param data: Dictionary with encrypted values
        :return: Dictionary with decrypted values
        """
        decrypted_data = {}
        for key, value in data.items():
            if value is not None:
                decrypted_data[key] = self.decrypt(value)
            else:
                decrypted_data[key] = None
        return decrypted_data


class CredentialEncryptor:
    """
    Specialized encryptor for database credentials.
    
    Provides convenient methods for encrypting and decrypting database
    credentials with built-in validation and error handling.
    
    Example:
        >>> cred_encryptor = CredentialEncryptor()
        >>> credentials = {
        ...     'username': 'admin',
        ...     'password': 'secret123',
        ...     'host': 'localhost',
        ...     'port': '5432'
        ... }
        >>> encrypted = cred_encryptor.encrypt_credentials(credentials)
        >>> decrypted = cred_encryptor.decrypt_credentials(encrypted)
    """
    
    def __init__(self, key_path: Optional[str] = None):
        """
        Initialize the CredentialEncryptor.
        
        :param key_path: Path to encryption key
        """
        self.encryption_manager = EncryptionManager(key_path)
    
    def encrypt_credentials(self, credentials: Dict[str, str]) -> Dict[str, str]:
        """
        Encrypt database credentials.
        
        :param credentials: Dictionary with credential keys like:
                          {'username': '...', 'password': '...', ...}
        :return: Dictionary with encrypted values
        :raises ValueError: If credentials are invalid
        """
        # Validate credentials
        required_fields = ['username', 'password', 'host', 'port']
        for field in required_fields:
            if field not in credentials or not credentials[field]:
                raise ValueError(f"Missing required credential field: {field}")
        
        try:
            encrypted = self.encryption_manager.encrypt_dict(credentials)
            logger.info("Credentials encrypted successfully")
            return encrypted
        except Exception as e:
            logger.error(f"Failed to encrypt credentials: {e}")
            raise
    
    def decrypt_credentials(self, encrypted_credentials: Dict[str, str]) -> Dict[str, str]:
        """
        Decrypt database credentials.
        
        :param encrypted_credentials: Dictionary with encrypted values
        :return: Dictionary with decrypted plaintext values
        """
        try:
            decrypted = self.encryption_manager.decrypt_dict(encrypted_credentials)
            logger.info("Credentials decrypted successfully")
            return decrypted
        except Exception as e:
            logger.error(f"Failed to decrypt credentials: {e}")
            raise
    
    def validate_credentials(self, credentials: Dict[str, str]) -> bool:
        """
        Validate credential format and required fields.
        
        :param credentials: Dictionary with credentials
        :return: True if valid, False otherwise
        """
        required_fields = ['username', 'password', 'host', 'port']
        for field in required_fields:
            if field not in credentials:
                logger.warning(f"Missing credential field: {field}")
                return False
            if not credentials[field]:
                logger.warning(f"Empty credential field: {field}")
                return False
        
        return True


# Singleton instance for application-wide use
_encryption_manager = None


def get_encryption_manager(key_path: Optional[str] = None) -> EncryptionManager:
    """
    Get or create a global EncryptionManager instance.
    
    :param key_path: Path to encryption key (only used on first call)
    :return: EncryptionManager instance
    """
    global _encryption_manager
    if _encryption_manager is None:
        _encryption_manager = EncryptionManager(key_path)
    return _encryption_manager


def get_credential_encryptor(key_path: Optional[str] = None) -> CredentialEncryptor:
    """
    Get a CredentialEncryptor instance.
    
    :param key_path: Path to encryption key
    :return: CredentialEncryptor instance
    """
    return CredentialEncryptor(key_path)
