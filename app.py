from datetime import datetime, timezone


from flask import Flask, jsonify, request


import json


import uuid


from email_validator import validate_email, EmailNotValidError # Import for email validation


app = Flask(__name__)


#  Stage 1: Minimal Flask App (Time API) 


@app.get("/time")


def get_time():


    """


    Returns the current server time in UTC and local time.


    Includes the 'server' field as per Exercise 2.


    """


    now_utc = datetime.now(timezone.utc)


    # Local time according to the server's timezone


    now_local = datetime.now()


    payload = {


        "utc_iso": now_utc.isoformat(),


        "local_iso": now_local.isoformat(),


        "server": "flask-warmup"  # Added from Exercise 2


    }


    return jsonify(payload), 200


#  Exercise 1: /ping Route 


@app.get("/ping")


def ping():


    """


    Returns a simple message indicating the API is alive.


    """


    return jsonify({"message": "API is alive"}), 200


#  Stage 2: Survey Submission API 


@app.post("/submit_survey")


def submit_survey():


    """


    Receives survey data, validates it, and appends it to survey_results.jsonl.


    """


    try:


        # 1. Get JSON data from the request


        data = request.get_json()


        if not data:


            return jsonify({"error": "Invalid JSON received. Please provide a JSON payload."}), 400


        # 2. Define required fields for validation


        required_fields = ["name", "email", "age", "satisfaction_score"]


        # 3. Validate presence of required fields


        for field in required_fields:


            if field not in data:


                return jsonify({"error": f"Missing required field: '{field}'"}), 400


        # 4. Validate data types and formats


        #   - Email format validation


        try:


            validate_email(data["email"], check_deliverability=False)


        except EmailNotValidError as e:


            return jsonify({"error": f"Invalid email address: {str(e)}"}), 400


        #   - Age validation (must be a non-negative integer)


        if not isinstance(data["age"], int) or data["age"] < 0:


             return jsonify({"error": "Age must be a non-negative integer."}), 400


        #   - Satisfaction score validation (number between 1 and 5)


        if not isinstance(data["satisfaction_score"], (int, float)) or not (1 <= data["satisfaction_score"] <= 5):


             return jsonify({"error": "Satisfaction score must be a number between 1 and 5."}), 400


        # 5. Generate a unique submission ID


        submission_id = str(uuid.uuid4())


        # 6. Append submission to JSON Lines file (survey_results.jsonl)


        #    The file will be created if it doesn't exist.


        try:


            # Add the submission_id to the data dictionary


            data["submission_id"] = submission_id


            with open("survey_results.jsonl", "a", encoding='utf-8') as f:


                json.dump(data, f)


                f.write('\n') # Each JSON object should be on its own line


        except IOError as e:


            app.logger.error(f"Error writing to survey_results.jsonl: {e}")


            return jsonify({"error": "Server error encountered while saving submission."}), 500


        # 7


