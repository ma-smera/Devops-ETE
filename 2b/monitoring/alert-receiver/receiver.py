"""Operations team notification endpoint: receives Alertmanager webhooks,
prints each notification to the log and lists them on a web page."""
from datetime import datetime, timezone

from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)
notifications = []

PAGE = """<!DOCTYPE html><html><head><title>Ops team notifications</title>
<style>body{font-family:Arial,sans-serif;margin:30px}table{border-collapse:collapse;width:100%}
td,th{border:1px solid #999;padding:6px 10px;text-align:left}th{background:#eee}
.firing{color:#b00;font-weight:bold}.resolved{color:#070;font-weight:bold}</style></head><body>
<h2>Operations team - alert notifications from Alertmanager</h2>
<table><tr><th>Received (UTC)</th><th>Status</th><th>Alert</th><th>Severity</th><th>Pod / deployment</th><th>Summary</th></tr>
{% for n in rows %}<tr><td>{{ n.time }}</td><td class="{{ n.status }}">{{ n.status|upper }}</td><td>{{ n.alert }}</td>
<td>{{ n.severity }}</td><td>{{ n.target }}</td><td>{{ n.summary }}</td></tr>{% endfor %}
</table></body></html>"""


@app.route("/alerts", methods=["POST"])
def alerts():
    payload = request.get_json(force=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    for a in payload.get("alerts", []):
        row = {
            "time": now,
            "status": a.get("status"),
            "alert": a["labels"].get("alertname"),
            "severity": a["labels"].get("severity", ""),
            "target": a["labels"].get("pod") or a["labels"].get("deployment", ""),
            "summary": a.get("annotations", {}).get("summary", ""),
        }
        notifications.insert(0, row)
        print(f"[{now}] NOTIFICATION to operations team: {row['status'].upper()} "
              f"{row['alert']} severity={row['severity']} target={row['target']} - {row['summary']}", flush=True)
    return jsonify({"received": len(payload.get("alerts", []))})


@app.route("/")
def index():
    return render_template_string(PAGE, rows=notifications)


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001)
