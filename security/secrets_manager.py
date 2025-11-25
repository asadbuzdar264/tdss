"""
Secrets Manager - Step 100
Secure API key and credential management with encryption.
"""

import os
import json
import base64
from pathlib import Path
from typing import Optional, Dict, Any
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
import logging

logger = logging.getLogger(__name__)


class SecretsManager:
    """
    Secure secrets management with encryption at rest.
    Supports .env file migration and key rotation.
    """
    
    def __init__(self, secrets_file: str = "data/secrets.enc", master_key: Optional[str] = None):
        self.secrets_file = secrets_file
        self._ensure_directory()
        
        # Get or create master key
        if master_key:
            self.master_key = master_key
        else:
            self.master_key = self._get_or_create_master_key()
        
        # Initialize Fernet cipher
        self.cipher = self._create_cipher(self.master_key)
        
        # Load secrets
        self.secrets = self._load_secrets()
        logger.info("SecretsManager initialized")
    
    def _ensure_directory(self):
        """Create data directory if it doesn't exist"""
        Path(self.secrets_file).parent.mkdir(parents=True, exist_ok=True)
    
    def _get_or_create_master_key(self) -> str:
        """Get master key from environment or create new one"""
        key = os.getenv('MASTER_KEY')
        if not key:
            # Generate new key
            key = Fernet.generate_key().decode()
            logger.warning("No MASTER_KEY found. Generated new key. Save this: " + key)
        return key
    
    def _create_cipher(self, master_key: str) -> Fernet:
        """Create Fernet cipher from master key"""
        # If master_key is not a valid Fernet key, derive one
        if len(master_key) != 44:  # Fernet keys are 44 chars
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=b'antigravity_salt',  # In production, use random salt
                iterations=100000,
            )
            key = base64.urlsafe_b64encode(kdf.derive(master_key.encode()))
        else:
            key = master_key.encode()
        
        return Fernet(key)
    
    def _load_secrets(self) -> Dict[str, str]:
        """Load and decrypt secrets from file"""
        if not os.path.exists(self.secrets_file):
            return {}
        
        try:
            with open(self.secrets_file, 'rb') as f:
                encrypted_data = f.read()
            
            decrypted_data = self.cipher.decrypt(encrypted_data)
            secrets = json.loads(decrypted_data.decode())
            logger.info(f"Loaded {len(secrets)} secrets")
            return secrets
        except Exception as e:
            logger.error(f"Failed to load secrets: {e}")
            return {}
    
    def _save_secrets(self):
        """Encrypt and save secrets to file"""
        try:
            json_data = json.dumps(self.secrets).encode()
            encrypted_data = self.cipher.encrypt(json_data)
            
            with open(self.secrets_file, 'wb') as f:
                f.write(encrypted_data)
            
            logger.info(f"Saved {len(self.secrets)} secrets")
        except Exception as e:
            logger.error(f"Failed to save secrets: {e}")
            raise
    
    def set_secret(self, key: str, value: str):
        """Set a secret value"""
        self.secrets[key] = value
        self._save_secrets()
        logger.info(f"Secret set: {key}")
    
    def get_secret(self, key: str, default: Optional[str] = None) -> Optional[str]:
        """Get a secret value"""
        return self.secrets.get(key, default)
    
    def delete_secret(self, key: str):
        """Delete a secret"""
        if key in self.secrets:
            del self.secrets[key]
            self._save_secrets()
            logger.info(f"Secret deleted: {key}")
    
    def list_keys(self) -> list:
        """List all secret keys (not values)"""
        return list(self.secrets.keys())
    
    def migrate_from_env(self, env_file: str = ".env"):
        """Migrate secrets from .env file"""
        if not os.path.exists(env_file):
            logger.warning(f"Env file not found: {env_file}")
            return 0
        
        count = 0
        with open(env_file, 'r') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    key, value = line.split('=', 1)
                    self.set_secret(key.strip(), value.strip())
                    count += 1
        
        logger.info(f"Migrated {count} secrets from {env_file}")
        return count
    
    def rotate_key(self, new_master_key: str):
        """Rotate master key (re-encrypt all secrets)"""
        # Decrypt with old key
        old_secrets = self.secrets.copy()
        
        # Create new cipher
        self.master_key = new_master_key
        self.cipher = self._create_cipher(new_master_key)
        
        # Re-encrypt with new key
        self.secrets = old_secrets
        self._save_secrets()
        
        logger.info("Master key rotated successfully")


# Global instance
_secrets_manager = None


def get_secrets_manager() -> SecretsManager:
    """Get global secrets manager instance"""
    global _secrets_manager
    if _secrets_manager is None:
        _secrets_manager = SecretsManager()
    return _secrets_manager
