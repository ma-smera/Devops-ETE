import os
import socket
from flask import Flask, render_template_string, redirect, url_for, jsonify

app = Flask(__name__)

# Non-sensitive settings come from a ConfigMap (environment variables)
APP_TITLE = os.getenv("APP_TITLE", "Cats vs Dogs")
WELCOME_MESSAGE = os.getenv("WELCOME_MESSAGE", "Which one do you like more?")
THEME_COLOR = os.getenv("THEME_COLOR", "#fdf6e3")
APP_ENV = os.getenv("APP_ENV", "dev")
DB_HOST = os.getenv("DB_HOST", "not set")

# Sensitive settings come from a Secret
DB_USERNAME = os.getenv("DB_USERNAME", "")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

votes = {"cats": 0, "dogs": 0}

PAGE = """
<!DOCTYPE html>
<html>
<head>
  <title>{{ title }}</title>
  <style>
    body { font-family: Arial, sans-serif; text-align: center; background: {{ color }}; margin-top: 40px; }
    h1 { font-size: 40px; }
    .btn { font-size: 24px; padding: 15px 40px; margin: 15px; border: none; border-radius: 8px; cursor: pointer; color: white; }
    .cats { background: #e67e22; }
    .dogs { background: #2980b9; }
    table { margin: 25px auto; border-collapse: collapse; font-size: 17px; }
    td { border: 1px solid #999; padding: 6px 16px; text-align: left; background: white; }
  </style>
</head>
<body>
  <h1>{{ title }}</h1>
  <p style="font-size:20px">{{ message }}</p>
  <form method="post" action="/vote/cats" style="display:inline"><button class="btn cats">Cats ({{ votes.cats }})</button></form>
  <form method="post" action="/vote/dogs" style="display:inline"><button class="btn dogs">Dogs ({{ votes.dogs }})</button></form>
  <table>
    <tr><td><b>Environment (ConfigMap)</b></td><td>{{ env }}</td></tr>
    <tr><td><b>Theme color (ConfigMap)</b></td><td>{{ color }}</td></tr>
    <tr><td><b>Database host (ConfigMap)</b></td><td>{{ db_host }}</td></tr>
    <tr><td><b>Database user (Secret)</b></td><td>{{ db_user }}</td></tr>
    <tr><td><b>Database password (Secret)</b></td><td>{{ db_pass }}</td></tr>
    <tr><td><b>Served by pod</b></td><td>{{ host }}</td></tr>
  </table>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(
        PAGE, title=APP_TITLE, message=WELCOME_MESSAGE, color=THEME_COLOR,
        env=APP_ENV, db_host=DB_HOST, votes=votes, host=socket.gethostname(),
        db_user=DB_USERNAME or "not set",
        db_pass=("*" * len(DB_PASSWORD) + " (loaded)") if DB_PASSWORD else "not set")


@app.route("/vote/<animal>", methods=["POST"])
def vote(animal):
    if animal in votes:
        votes[animal] += 1
    return redirect(url_for("index"))


@app.route("/api/votes")
def api_votes():
    return jsonify(votes)


@app.route("/api/reset", methods=["POST"])
def api_reset():
    old = dict(votes)
    votes["cats"] = 0
    votes["dogs"] = 0
    return jsonify({"cleared": old, "now": votes})


@app.route("/health")
def health():
    return {"status": "ok"}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
