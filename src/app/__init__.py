from flask import Flask, render_template, request, session, abort
import secrets
import hmac
from config import Config
from .db import init_db
from .ml import ProblemClassifier
from .routes.auth import bp as auth_bp
from .routes.user import bp as user_bp
from .routes.requests import bp as requests_bp
from .routes.provider import bp as provider_bp
from .routes.admin import bp as admin_bp
from .routes.reports import bp as reports_bp

def create_app(test_config=None):
    app=Flask(__name__, template_folder="templates", static_folder="static")
    app.config.from_object(Config)
    if test_config: app.config.update(test_config)
    init_db(app.config["DATABASE"])
    app.extensions["problem_classifier"]=ProblemClassifier(app.config["TRAINING_DATA"])
    for bp in (auth_bp,user_bp,requests_bp,provider_bp,admin_bp,reports_bp): app.register_blueprint(bp)
    @app.before_request
    def protect_forms():
        if request.method == "POST" and app.config.get("CSRF_ENABLED", True):
            token = session.get("csrf_token", "")
            if not token or not hmac.compare_digest(token, request.form.get("csrf_token", "")):
                abort(400)
    @app.after_request
    def security_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "same-origin"
        return response
    @app.errorhandler(400)
    def invalid(e):
        return render_template("message.html", title="Invalid request", message="Check the submitted information and try again."), 400
    @app.context_processor
    def inject_globals():
        from .security import current_user
        return {"csrf_token":session.setdefault("csrf_token", secrets.token_hex(32)),"current_user":current_user(),"app_name":"Local Service Connect"}
    @app.get("/")
    def home():
        from .db import get_db
        db=get_db(app.config["DATABASE"])
        counts={"requests":db.execute("SELECT COUNT(*) FROM service_requests").fetchone()[0],"providers":db.execute("SELECT COUNT(*) FROM providers WHERE approved=1").fetchone()[0],"categories":db.execute("SELECT COUNT(*) FROM categories WHERE active=1").fetchone()[0]}
        active_categories=[r[0] for r in db.execute("SELECT name FROM categories WHERE active=1")]
        db.close()
        return render_template("index.html",counts=counts,active_categories=active_categories)
    @app.errorhandler(403)
    def forbidden(e): return render_template("message.html",title="Access denied",message="You do not have permission to access this page."),403
    @app.errorhandler(404)
    def missing(e): return render_template("message.html",title="Not found",message="The requested record was not found."),404
    return app
