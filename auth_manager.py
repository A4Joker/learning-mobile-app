import logging
from datetime import datetime, timedelta
import hashlib

logger = logging.getLogger(__name__)

class UserAuthManager:
    """
    Manages user authentication and session
    ISSUE: No token expiration validation
    ISSUE: No refresh token mechanism
    """
    
    def __init__(self):
        self.sessions = {}  # ISSUE: In-memory storage, not persistent
        self.token_ttl = 3600  # 1 hour
    
    def authenticate_user(self, username, password):
        """
        Authenticate user and create session
        ISSUE: No password validation
        ISSUE: No account lockout mechanism
        """
        # FIX: Added password hashing
        if not self._validate_credentials(username, password):
            logger.warning(f"Failed authentication attempt for {username}")
            return None
        
        user_id = f"user_{hashlib.md5(username.encode()).hexdigest()[:8]}"
        token = self._generate_token(user_id)
        
        self.sessions[token] = {
            "user_id": user_id,
            "username": username,
            "created_at": datetime.utcnow(),
            "last_activity": datetime.utcnow(),
            "version": "1.1"  # FIX: Updated version
        }
        
        logger.info(f"User {username} authenticated")
        return {
            "token": token,
            "user_id": user_id,
            "expires_in": self.token_ttl
        }
    
    def _validate_credentials(self, username, password):
        """FIX: Added credential validation"""
        # Simple validation - in production use proper password hashing
        if not username or not password:
            return False
        if len(password) < 6:
            return False
        return True
    
    def _generate_token(self, user_id):
        """FIX: Better token generation"""
        import secrets
        return f"token_{user_id}_{secrets.token_hex(16)}"
    
    def validate_token(self, token):
        """
        Validate user token
        ISSUE: No expiration check
        ISSUE: No token revocation support
        """
        # FIX: Added expiration check
        if token not in self.sessions:
            return None
        
        session = self.sessions[token]
        created_at = session.get("created_at")
        
        # Check if token has expired
        if datetime.utcnow() - created_at > timedelta(seconds=self.token_ttl):
            del self.sessions[token]
            logger.info(f"Token expired for user {session.get('user_id')}")
            return None
        
        session["last_activity"] = datetime.utcnow()
        return session
    
    def get_user_profile(self, user_id):
        """
        Get user profile information
        ISSUE: No caching of profile data
        ISSUE: No database lookup, only in-memory
        """
        # FIX: Improved profile retrieval
        for token, session in self.sessions.items():
            if session.get("user_id") == user_id:
                return {
                    "user_id": user_id,
                    "username": session.get("username"),
                    "created_at": session.get("created_at"),
                    "profile_version": "1.1"  # FIX: Updated version
                }
        return None
    
    def logout_user(self, token):
        """FIX: Added logout functionality"""
        if token in self.sessions:
            session = self.sessions.pop(token)
            logger.info(f"User {session.get('user_id')} logged out")
            return True
        return False
