from flask import Flask, jsonify
from flask_cors import CORS

app = Flask(__name__)

CORS(app, resources={r"/api/*": {"origins": "http://127.0.0.1:5173"}})

@app.route('/api/status', methods=['GET'])
def get_status():
    return jsonify({"message": "Flask and Vue are successfully connected!"})

if __name__ == '__main__':
    app.run(debug=True, port=5000)