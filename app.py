from flask import jsonify

@app.route("/ping", methods=["GET"])
def ping():
    return jsonify({"message": "API is alive"}), 200
