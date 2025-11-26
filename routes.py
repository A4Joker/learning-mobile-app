from flask import Blueprint, request, jsonify
import requests
import logging
from content_manager import AdaptiveContentManager
from auth_manager import UserAuthManager

logger = logging.getLogger(__name__)

content_bp = Blueprint('content', __name__, url_prefix='/api/v1/content')
auth_bp = Blueprint('auth', __name__, url_prefix='/api/v1/auth')
sync_bp = Blueprint('sync', __name__, url_prefix='/api/v1/sync')

# Initialize managers
content_manager = AdaptiveContentManager('http://localhost:5000')
auth_manager = UserAuthManager()

@auth_bp.route('/login', methods=['POST'])
def login():
    """User login"""
    data = request.json
    username = data.get('username')
    password = data.get('password')
    
    # ISSUE: No input validation
    result = auth_manager.authenticate_user(username, password)
    
    if result:
        return jsonify(result), 200
    return jsonify({"error": "Invalid credentials"}), 401

@auth_bp.route('/validate', methods=['POST'])
def validate_token():
    """Validate user token"""
    token = request.headers.get('Authorization', '').replace('Bearer ', '')
    
    # ISSUE: No error handling for missing token
    session = auth_manager.validate_token(token)
    
    if session:
        return jsonify({"valid": True, "user_id": session.get("user_id")}), 200
    return jsonify({"valid": False}), 401

@content_bp.route('/adaptive/<user_id>', methods=['GET'])
def get_adaptive_content(user_id):
    """Get adaptive content for user"""
    # ISSUE: No authentication check
    # ISSUE: No authorization - user could access other user's content
    content = content_manager.get_user_content(user_id)
    
    return jsonify(content), 200

@content_bp.route('/difficulty-reset/<user_id>/<topic_id>', methods=['POST'])
def reset_difficulty(user_id, topic_id):
    """
    Reset difficulty for a topic
    ISSUE: Doesn't match API service expectations
    API expects difficulty adjustment through performance, not direct reset
    """
    current_difficulty = request.json.get('current_difficulty', 'medium')
    
    # ISSUE: No validation that topic exists
    # ISSUE: No check if user has access to topic
    reset_difficulty = "easy"
    
    return jsonify({
        "topic_id": topic_id,
        "previous_difficulty": current_difficulty,
        "new_difficulty": reset_difficulty,
        "reason": "User requested reset"  # ISSUE: Should log reason properly
    }), 200

@sync_bp.route('/performance', methods=['POST'])
def sync_performance():
    """Sync performance data with API service"""
    data = request.json
    user_id = data.get('user_id')
    topic_id = data.get('topic_id')
    score = data.get('score')
    time_spent = data.get('time_spent')
    
    # ISSUE: No input validation
    success = content_manager.sync_performance_with_api(user_id, topic_id, score, time_spent)
    
    if success:
        return jsonify({"status": "synced"}), 200
    return jsonify({"status": "sync_failed"}), 500

@sync_bp.route('/user-profile/<user_id>', methods=['GET'])
def get_user_profile(user_id):
    """Get user profile"""
    # ISSUE: No authentication check
    profile = auth_manager.get_user_profile(user_id)
    
    if profile:
        return jsonify(profile), 200
    return jsonify({"error": "User not found"}), 404
