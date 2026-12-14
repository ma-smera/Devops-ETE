import os
import socket
from flask import Flask, render_template_string, redirect, url_for, jsonify

app = Flask(__name__)

# Version is set at build time by the CI/CD pipeline
APP_VERSION = os.getenv("APP_VERSION", "dev")
GIT_COMMIT = os.getenv("GIT_COMMIT", "local")
WELCOME_MESSAGE = "Which one do you like more? Cast your vote!"

votes = {"cats": 0, "dogs": 0}

PAGE = """
<!DOCTYPE html>
<html>
<head>
  <title>Cats vs Dogs</title>
  <style>
    body { font-family: Arial, sans-serif; text-align: center; background: #fdf6e3; margin-top: 50px; }
    h1 { font-size: 42px; }
    .btn { font-size: 24px; padding: 15px 40px; margin: 20px; border: none; border-radius: 8px; cursor: pointer; color: white; }
    .cats { background: #e67e22; }
    .dogs { background: #2980b9; }
    .info { margin-top: 25px; font-size: 18px; color: #333; }
    .badge { display: inline-block; background: #2c3e50; color: white; padding: 6px 14px; border-radius: 6px; }
  </style>
</head>
<body>
  <h1>Cats vs Dogs</h1>
  <p style="font-size:20px">{{ message }}</p>
  <form method="post" action="/vote/cats" style="display:inline"><button class="btn cats">Cats ({{ votes.cats }})</button></form>
  <form method="post" action="/vote/dogs" style="display:inline"><button class="btn dogs">Dogs ({{ votes.dogs }})</button></form>
  <p style="font-size:20px"><b>Total votes:</b> {{ votes.cats + votes.dogs }}</p>
  <div class="info">
    <p><span class="badge">Version {{ version }}</span></p>
    <p><b>Git commit:</b> {{ commit }}</p>
    <p><b>Deployed by:</b> GitHub Actions CI/CD pipeline</p>
    <p><b>Served by pod:</b> {{ host }}</p>
  </div>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(PAGE, message=WELCOME_MESSAGE, votes=votes,
                                  version=APP_VERSION, commit=GIT_COMMIT,
                                  host=socket.gethostname())


@app.route("/vote/<animal>", methods=["POST"])
def vote(animal):
    if animal not in votes:
        return jsonify({"error": "unknown animal"}), 404
    votes[animal] += 1
    return redirect(url_for("index"))


@app.route("/api/votes")
def api_votes():
    return jsonify(votes)


@app.route("/api/total")
def api_total():
    return jsonify({"total": votes["cats"] + votes["dogs"]})


@app.route("/health")
def health():
    return jsonify({"status": "ok", "version": APP_VERSION})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
