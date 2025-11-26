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
    
    def get_user_content(self, user_id):
        """
        Fetch content adapted to user's proficiency level
        ISSUE: Doesn't validate user_id format
        ISSUE: No error handling for API failures
        """
        try:
            # ISSUE: Expects proficiency as 0-100, but API returns raw average
            # This is a cross-repo inconsistency with learning-api-service
            response = requests.get(
                f"{self.api_url}/api/v1/recommendations/next-topic/{user_id}",
                timeout=self.timeout
            )
            response.raise_for_status()
            data = response.json()
            
            proficiency = data.get('current_proficiency')
            topics = data.get('recommended_topics', [])
            
            # ISSUE: No validation that proficiency is between 0-100
            return self._prepare_content(proficiency, topics)
        except requests.RequestException as e:
            logger.error(f"Failed to fetch content for user {user_id}: {e}")
            # ISSUE: Returns empty content instead of cached/default content
            return {"topics": [], "difficulty": "unknown"}
    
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
        payload = {
            "user_id": user_id,
            "topic_id": topic_id,
            "score": score,
            "time_spent": time_spent
        }
        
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
            logger.error(f"Failed to sync performance: {e}")
            # ISSUE: Silently fails without queue for retry
            return False
