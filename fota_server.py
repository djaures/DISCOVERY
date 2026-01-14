from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/metadata")
def metadata():
    return jsonify({
        "version": "v1.1",
        "critical": True,
        "signature_valid": True
    })

if __name__ == "__main__":
    print("🛰️ Serveur FOTA KEMET – EN LIGNE")
    app.run(port=5000)
