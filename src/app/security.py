from functools import wraps
from flask import session,redirect,url_for,flash,abort,current_app
from .db import get_db
def current_user():
    uid=session.get("user_id")
    if not uid:return None
    db=get_db(current_app.config["DATABASE"]); row=db.execute("SELECT id,name,email,phone,role,active FROM users WHERE id=?",(uid,)).fetchone(); db.close()
    if not row or not row["active"]: session.clear(); return None
    return dict(row)
def login_required(fn):
    @wraps(fn)
    def wrapped(*a,**kw):
        if not current_user(): flash("Please log in to continue.","error"); return redirect(url_for("auth.login"))
        return fn(*a,**kw)
    return wrapped
def roles(*allowed):
    def decorate(fn):
        @wraps(fn)
        def wrapped(*a,**kw):
            user=current_user()
            if not user:return redirect(url_for("auth.login"))
            if user["role"] not in allowed: abort(403)
            return fn(*a,**kw)
        return wrapped
    return decorate
