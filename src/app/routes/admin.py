from flask import Blueprint,render_template,request,redirect,url_for,current_app,abort
from ..security import login_required,roles
from ..db import get_db
import sqlite3
from flask import flash
bp=Blueprint("admin",__name__)
@bp.get("/admin")
@login_required
@roles("admin")
def dashboard():
 db=get_db(current_app.config["DATABASE"]);users=[dict(r) for r in db.execute("SELECT id,name,email,role,active FROM users ORDER BY id DESC")];providers=[dict(r) for r in db.execute("SELECT u.id,u.name,u.email,p.business_name,p.service_area,p.approved,p.availability FROM providers p JOIN users u ON u.id=p.user_id")];requests=[dict(r) for r in db.execute("SELECT sr.*,u.name customer FROM service_requests sr JOIN users u ON u.id=sr.user_id ORDER BY sr.id DESC")];cats=[dict(r) for r in db.execute("SELECT * FROM categories ORDER BY name")];db.close();return render_template("admin.html",users=users,providers=providers,requests=requests,categories=cats)
@bp.post("/admin/users/<int:uid>/active")
@login_required
@roles("admin")
def user_active(uid):
 db=get_db(current_app.config["DATABASE"]);db.execute("UPDATE users SET active=? WHERE id=? AND role!='admin'",(1 if request.form.get("active")=="1" else 0,uid));db.commit();db.close();return redirect(url_for("admin.dashboard"))
@bp.post("/admin/providers/<int:uid>/approval")
@login_required
@roles("admin")
def provider_approval(uid):
 db=get_db(current_app.config["DATABASE"]);db.execute("UPDATE providers SET approved=? WHERE user_id=?",(1 if request.form.get("approved")=="1" else 0,uid));db.commit();db.close();return redirect(url_for("admin.dashboard"))
@bp.post("/admin/categories")
@login_required
@roles("admin")
def add_category():
 name=request.form.get("name","").strip()
 if not name or len(name)>60:abort(400)
 db=get_db(current_app.config["DATABASE"]);
 if db.execute("SELECT 1 FROM categories WHERE lower(name)=lower(?)",(name,)).fetchone():db.close();flash("Category already exists.","error");return redirect(url_for("admin.dashboard"))
 db.execute("INSERT INTO categories(name) VALUES(?)",(name,));db.commit();db.close();return redirect(url_for("admin.dashboard"))
@bp.post("/admin/categories/<int:cid>/update")
@login_required
@roles("admin")
def update_category(cid):
 name=request.form.get("name","").strip()
 if not name or len(name)>60:abort(400)
 db=get_db(current_app.config["DATABASE"]);old=db.execute("SELECT name FROM categories WHERE id=?",(cid,)).fetchone()
 if not old:db.close();abort(404)
 if db.execute("SELECT 1 FROM categories WHERE lower(name)=lower(?) AND id!=?",(name,cid)).fetchone():db.close();flash("Category already exists.","error");return redirect(url_for("admin.dashboard"))
 try:
  db.execute("UPDATE categories SET name=? WHERE id=?",(name,cid))
  db.execute("UPDATE service_requests SET final_category=? WHERE final_category=? AND status IN ('Submitted','Rejected','Sent to Provider')",(name,old[0]))
  db.commit()
 except sqlite3.IntegrityError:db.rollback();flash("Category name already exists.","error")
 finally:db.close()
 return redirect(url_for("admin.dashboard"))
@bp.post("/admin/categories/<int:cid>/active")
@login_required
@roles("admin")
def category_active(cid):
 db=get_db(current_app.config["DATABASE"]);db.execute("UPDATE categories SET active=? WHERE id=?",(1 if request.form.get("active")=="1" else 0,cid));db.commit();db.close();return redirect(url_for("admin.dashboard"))
@bp.post("/admin/categories/<int:cid>/delete")
@login_required
@roles("admin")
def delete_category(cid):
 db=get_db(current_app.config["DATABASE"]);used=db.execute("SELECT 1 FROM categories c WHERE c.id=? AND (EXISTS(SELECT 1 FROM provider_categories pc WHERE pc.category_id=c.id) OR EXISTS(SELECT 1 FROM service_requests sr WHERE sr.final_category=c.name OR sr.predicted_category=c.name))",(cid,)).fetchone()
 if used:db.execute("UPDATE categories SET active=0 WHERE id=?",(cid,))
 else:db.execute("DELETE FROM categories WHERE id=?",(cid,))
 db.commit();db.close();return redirect(url_for("admin.dashboard"))
@bp.post("/admin/requests/<int:rid>/remove")
@login_required
@roles("admin")
def remove_request(rid):
 db=get_db(current_app.config["DATABASE"]);db.execute("DELETE FROM service_requests WHERE id=?",(rid,));db.commit();db.close();return redirect(url_for("admin.dashboard"))
