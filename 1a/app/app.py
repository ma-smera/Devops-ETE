import os
import socket
from flask import Flask, render_template_string, redirect, url_for

app = Flask(__name__)

VERSION = os.getenv("APP_VERSION", "v1")
votes = {"cats": 0, "dogs": 0}

PAGE = """
<!DOCTYPE html>
<html>
<head>
  <title>Cats vs Dogs</title>
  <style>
    body { font-family: Arial, sans-serif; text-align: center; background: {{ bg }}; margin-top: 60px; }
    h1 { font-size: 42px; }
    .btn { font-size: 24px; padding: 15px 40px; margin: 20px; border: none; border-radius: 8px; cursor: pointer; color: white; }
    .cats { background: #e67e22; }
    .dogs { background: #2980b9; }
    .info { margin-top: 30px; font-size: 18px; color: #333; }
  </style>
</head>
<body>
  <h1>Cats vs Dogs</h1>
  <p>Which one do you like more? Cast your vote!</p>
  <form method="post" action="/vote/cats" style="display:inline"><button class="btn cats">Cats ({{ votes.cats }})</button></form>
  <form method="post" action="/vote/dogs" style="display:inline"><button class="btn dogs">Dogs ({{ votes.dogs }})</button></form>
  <div class="info">
    <p><b>App version:</b> {{ version }}</p>
    <p><b>Served by pod:</b> {{ host }}</p>
  </div>
</body>
</html>
"""


@app.route("/")
def index():
    bg = "#fdf6e3" if VERSION == "v1" else "#e8f8f5"
    return render_template_string(PAGE, votes=votes, version=VERSION,
                                  host=socket.gethostname(), bg=bg)


@app.route("/vote/<animal>", methods=["POST"])
def vote(animal):
    if animal in votes:
        votes[animal] += 1
    return redirect(url_for("index"))


@app.route("/health")
def health():
    return {"status": "ok", "version": VERSION}


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
