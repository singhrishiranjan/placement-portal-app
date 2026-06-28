from flask import Blueprint, jsonify

# Create a Blueprint named 'api'. All routes registered to this blueprint will be prefixed with '/api'
api_bp = Blueprint('api', __name__, url_prefix='/api')

@api_bp.route('/status', methods=['GET'])
def get_status():
    return jsonify({"message": "Flask, Vue, and SQLite are successfully connected via Blueprints!"})

# You can add more routes here later, e.g.,
# @api_bp.route('/auth/login', methods=['POST'])
# ...