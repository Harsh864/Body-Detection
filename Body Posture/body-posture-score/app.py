from flask import Flask, request, jsonify
from flask_cors import CORS
from posture_detector import get_posture_score
import os

app = Flask(__name__)
CORS(app) # Enable CORS for all routes

@app.route('/analyze', methods=['POST'])
def analyze_posture():
    if 'image' not in request.files:
        return jsonify({"error": "No image part in the request"}), 400
    
    try:
        file = request.files['image']
        image_bytes = file.read()

        result = get_posture_score(image_bytes)
        return jsonify(result)
    except Exception as e:
        # Log the full error for debugging on the server
        print(f"An unexpected error occurred: {e}")
        # Return a generic, clean JSON error to the client
        return jsonify({"error": "An internal server error occurred during analysis."}), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5001)
