from flask import Blueprint, jsonify

# Prefix all routes here with /api/student
student_bp = Blueprint('student', __name__, url_prefix='/api/student')

@student_bp.route('/drives', methods=['GET'])
def approved_drives():
    # Placeholder for fetching all approved placement drives for the student feed
    return jsonify({"message": "Student drives endpoint ready to be implemented."})