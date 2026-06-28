from flask import Blueprint, jsonify

# Prefix all routes here with /api/admin
admin_bp = Blueprint('admin', __name__, url_prefix='/api/admin')

@admin_bp.route('/dashboard', methods=['GET'])
def admin_dashboard():
    # Placeholder for fetching counts of students, companies, and drives
    return jsonify({"message": "Admin dashboard endpoint ready to be implemented."})