import logging
from datetime import datetime, timedelta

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
        # ISSUE: Hardcoded credentials for demo
        if username == "demo_user" and password == "demo_pass":
            user_id = "user_123"
            token = f"token_{user_id}_{datetime.utcnow().timestamp()}"
            
            self.sessions[token] = {
                "user_id": user_id,
                "username": username,
                "created_at": datetime.utcnow(),
                "last_activity": datetime.utcnow(),
                "version": "1.0"  # ISSUE: Hardcoded version
            }
            
            logger.info(f"User {username} authenticated")
            return {
                "token": token,
                "user_id": user_id,
                "expires_in": self.token_ttl
            }
        
        logger.warning(f"Failed authentication attempt for {username}")
        return None
    
    def validate_token(self, token):
        """
        Validate user token
        ISSUE: No expiration check
        ISSUE: No token revocation support
        """
        if token in self.sessions:
            session = self.sessions[token]
            session["last_activity"] = datetime.utcnow()
            return session
        return None
    
    def get_user_profile(self, user_id):
        """
        Get user profile information
        ISSUE: No caching of profile data
        ISSUE: No database lookup, only in-memory
        """
        for token, session in self.sessions.items():
            if session.get("user_id") == user_id:
                return {
                    "user_id": user_id,
                    "username": session.get("username"),
                    "created_at": session.get("created_at"),
                    "profile_version": "1.0"  # ISSUE: Doesn't match API version format
                }
        return None
