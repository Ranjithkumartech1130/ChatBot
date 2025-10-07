from flask import Flask, request, jsonify
import os
import requests
import json

app = Flask(__name__)

# ✅ Get API key from environment variable for security
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI_API_KEY environment variable is required")

MODEL = "gemini-2.5-flash"

@app.route("/chat", methods=["POST"])
def chat():
    try:
        # Get user input from request
        user_input = request.json.get("message", "")
        if not user_input:
            return jsonify({"error": "No input provided"}), 400

        # Construct API URL with key from environment
        url = f"https://generativelanguage.googleapis.com/v1/models/{MODEL}:generateContent?key={GEMINI_API_KEY}"

        # Prepare payload
        payload = {
            "contents": [
                {
                    "parts": [
                        {
                            "text": user_input
                        }
                    ]
                }
            ]
        }

        headers = {
            'Content-Type': 'application/json'
        }

        print(f"Sending request to Gemini API with payload: {json.dumps(payload, indent=2)}")

        # Make API request
        response = requests.post(url, headers=headers, json=payload)
        
        # Check if request was successful
        if response.status_code != 200:
            return jsonify({
                "error": f"API request failed with status {response.status_code}",
                "details": response.text
            }), 500

        # Parse the JSON response
        response_data = response.json()
        
        # Extract the generated text from the response
        if 'candidates' in response_data and len(response_data['candidates']) > 0:
            generated_text = response_data['candidates'][0]['content']['parts'][0]['text']
            return jsonify({"response": generated_text})
        else:
            return jsonify({"error": "No response generated"}), 500

    except requests.RequestException as e:
        return jsonify({"error": f"Request error: {str(e)}"}), 500
    except json.JSONDecodeError as e:
        return jsonify({"error": f"JSON parsing error: {str(e)}"}), 500
    except Exception as e:
        return jsonify({"error": f"Unexpected error: {str(e)}"}), 500

@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint"""
    return jsonify({"status": "healthy", "model": MODEL})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)