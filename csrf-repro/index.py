"""Minimal reproduction of a Checkmarx-style CSRF finding (CWE-352).

Run:  pip install flask && python index.py
Intentionally vulnerable. Local testing only.
"""
from flask import Flask, request, session, redirect, jsonify

app = Flask(__name__)
app.secret_key = "dev-only-secret"

# Fake "database": order id -> owner
ORDERS = {
    "1": {"owner": "alice", "status": "pending"},
    "2": {"owner": "alice", "status": "pending"},
}


@app.route("/")
def home():
    user = session.get("user")
    if not user:
        return 'Not logged in. <a href="/login?user=alice">Login as alice</a>'
    return jsonify(user=user, orders=ORDERS)


@app.route("/login")
def login():
    session["user"] = request.args.get("user", "alice")
    return redirect("/")


# --------------------------------------------------------------------------
# padding so the vulnerable line below lands on line 68, like the finding
# --------------------------------------------------------------------------
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
#
@app.route("/cancel_order", methods=["GET", "POST"])
def cancel_order():
    if "user" not in session:
        return "unauthorized", 401
    order_id = request.values.get("id")  # <-- line 68: user-controlled id, no CSRF token
    order = ORDERS.get(order_id)
    if not order or order["owner"] != session["user"]:
        return "not found", 404
    order["status"] = "cancelled"  # state-changing action
    return jsonify(ok=True, order=order)


# --- Pattern 2: state change via GET -----------------------------------------
@app.route("/delete_order")
def delete_order():
    if "user" not in session:
        return "unauthorized", 401
    ORDERS.pop(request.args.get("id"), None)
    return jsonify(ok=True, orders=ORDERS)


# --- Pattern 1: JSON API, session check only, no token -------------------------
@app.route("/api/change_owner", methods=["POST"])
def change_owner():
    if "user" not in session:
        return "unauthorized", 401
    # force=True ignores Content-Type, so a text/plain cross-site form works too
    data = request.get_json(force=True, silent=True) or {}
    if data.get("id") in ORDERS:
        ORDERS[data["id"]]["owner"] = data.get("owner", "mallory")
    return jsonify(ok=True, orders=ORDERS)


# --- Pattern 3: permissive cookie ----------------------------------------------
# SameSite=None (+Secure) sends the session cookie on cross-site requests.
# Secure is off here so it works over http://localhost; browsers that insist on
# Secure for SameSite=None may need https or Firefox/Safari for testing.
app.config.update(SESSION_COOKIE_SAMESITE=None, SESSION_COOKIE_SECURE=False)


# --- Pattern 4: reflective CORS with credentials -------------------------------
@app.after_request
def cors(resp):
    origin = request.headers.get("Origin")
    if origin:
        resp.headers["Access-Control-Allow-Origin"] = origin  # reflects anything
        resp.headers["Access-Control-Allow-Credentials"] = "true"
    return resp


if __name__ == "__main__":
    app.run(port=5000)
