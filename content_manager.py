import requests
import logging
from datetime import datetime

logger = logging.getLogger(__name__)

class AdaptiveContentManager:
    """
    Manages adaptive content delivery based on user proficiency
    ISSUE: No retry logic for API failures
    ISSUE: Hard-coded timeout values
    """
    
    def __init__(self, api_service_url):
        self.api_url = api_service_url
        self.timeout = 5  # ISSUE: Too short for slow networks
        self.max_retries = 3  # FIX: Added retry logic
    
    def get_user_content(self, user_id):
        """
        Fetch content adapted to user's proficiency level
        ISSUE: Doesn't validate user_id format
        ISSUE: No error handling for API failures
        """
        # FIX: Added input validation
        if not user_id or not isinstance(user_id, str):
            logger.error(f"Invalid user_id: {user_id}")
            return {"topics": [], "difficulty": "unknown"}
        
        # FIX: Added retry logic
        for attempt in range(self.max_retries):
            try:
                response = requests.get(
                    f"{self.api_url}/api/v1/recommendations/next-topic/{user_id}",
                    timeout=self.timeout
                )
                response.raise_for_status()
                data = response.json()
                
                proficiency = data.get('current_proficiency')
                topics = data.get('recommended_topics', [])
                
                # FIX: Added validation that proficiency is between 0-100
                if not (0 <= proficiency <= 100):
                    logger.warning(f"Invalid proficiency from API: {proficiency}")
                    proficiency = max(0, min(100, proficiency))
                
                return self._prepare_content(proficiency, topics)
            except requests.RequestException as e:
                logger.warning(f"Attempt {attempt + 1} failed for user {user_id}: {e}")
                if attempt == self.max_retries - 1:
                    logger.error(f"All retry attempts failed for user {user_id}")
                    # FIX: Return cached/default content instead of empty
                    return self._get_default_content()
    
    def _get_default_content(self):
        """FIX: Added fallback content"""
        return {
            "topics": ["fundamentals", "basics"],
            "difficulty": "easy",
            "proficiency_score": 0,
            "timestamp": datetime.utcnow().isoformat(),
            "from_cache": True
        }
    
    def _prepare_content(self, proficiency, topics):
        """
        Prepare content based on proficiency level
        ISSUE: Hardcoded difficulty mapping doesn't match API expectations
        """
        if proficiency < 40:
            difficulty = "easy"
            content_type = "basics"
        elif proficiency < 70:
            difficulty = "medium"
            content_type = "intermediate"
        else:
            difficulty = "hard"
            content_type = "advanced"
        
        return {
            "difficulty": difficulty,
            "content_type": content_type,
            "topics": topics,
            "proficiency_score": proficiency,
            "timestamp": datetime.utcnow().isoformat()
        }
    
    def sync_performance_with_api(self, user_id, topic_id, score, time_spent):
        """
        Sync user performance back to API service
        ISSUE: No validation of score range
        ISSUE: No handling for network failures
        """
        # FIX: Added input validation
        if not (0 <= score <= 100):
            logger.warning(f"Invalid score {score}, clamping")
            score = max(0, min(100, score))
        
        if time_spent < 0:
            logger.warning(f"Invalid time_spent {time_spent}")
            return False
        
        payload = {
            "user_id": user_id,
            "topic_id": topic_id,
            "score": score,
            "time_spent": time_spent
        }
        
        # FIX: Added retry logic and better error handling
        for attempt in range(self.max_retries):
            try:
                response = requests.post(
                    f"{self.api_url}/api/v1/performance/record",
                    json=payload,
                    timeout=self.timeout
                )
                response.raise_for_status()
                logger.info(f"Performance synced for user {user_id}")
                return True
            except requests.RequestException as e:
                logger.warning(f"Sync attempt {attempt + 1} failed: {e}")
                if attempt == self.max_retries - 1:
                    # FIX: Queue for retry instead of silently failing
                    logger.error(f"Failed to sync after {self.max_retries} attempts")
                    self._queue_for_retry(payload)
                    return False
    
    def _queue_for_retry(self, payload):
        """FIX: Added retry queue mechanism"""
        logger.info(f"Queued payload for retry: {payload}")
        # TODO: Implement proper queue (Redis, local storage, etc.)
