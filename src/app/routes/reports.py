from flask import Blueprint,render_template,current_app
from ..security import login_required,roles
from ..db import get_db
bp=Blueprint("reports",__name__)
@bp.get("/admin/reports")
@login_required
@roles("admin")
def dashboard():
 db=get_db(current_app.config["DATABASE"]);data={}
 data["users"]=db.execute("SELECT COUNT(*) FROM users").fetchone()[0];data["active_users"]=db.execute("SELECT COUNT(*) FROM users WHERE active=1").fetchone()[0];data["providers"]=db.execute("SELECT COUNT(*) FROM providers").fetchone()[0];data["approved_providers"]=db.execute("SELECT COUNT(*) FROM providers WHERE approved=1").fetchone()[0];data["requests"]=db.execute("SELECT COUNT(*) FROM service_requests").fetchone()[0];data["completed"]=db.execute("SELECT COUNT(*) FROM service_requests WHERE status='Completed'").fetchone()[0];data["cancelled"]=db.execute("SELECT COUNT(*) FROM service_requests WHERE status='Cancelled'").fetchone()[0];data["categories"]=db.execute("SELECT COUNT(*) FROM categories WHERE active=1").fetchone()[0];data["by_status"]=[dict(r) for r in db.execute("SELECT status,COUNT(*) total FROM service_requests GROUP BY status ORDER BY total DESC")];data["by_category"]=[dict(r) for r in db.execute("SELECT final_category category,COUNT(*) total FROM service_requests GROUP BY final_category ORDER BY total DESC")];db.close();return render_template("reports.html",data=data)
