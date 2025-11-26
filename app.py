from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import os
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def create_app():
    app = Flask(__name__)
    CORS(app)
    
    # Configuration
    app.config['API_SERVICE_URL'] = os.getenv('API_SERVICE_URL', 'http://localhost:5000')
    app.config['NOTIFICATION_SERVICE_URL'] = os.getenv('NOTIFICATION_SERVICE_URL', 'http://localhost:5001')
    
    # Register blueprints
    from app.routes import content_bp, auth_bp, sync_bp
    app.register_blueprint(content_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(sync_bp)
    
    logger.info("Learning Mobile App initialized")
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5001)
