from flask import Blueprint,render_template,request,redirect,url_for,flash,current_app,abort
from ..security import login_required,roles,current_user
from ..db import get_db
bp=Blueprint("user",__name__)
@bp.route("/profile",methods=["GET","POST"])
@login_required
@roles("user")
def profile():
 u=current_user();db=get_db(current_app.config["DATABASE"])
 if request.method=="POST":
  name=request.form.get("name","").strip();phone=request.form.get("phone","").strip()
  if not name or len(name)>120 or not phone or len(phone)>40:db.close();abort(400)
  db.execute("UPDATE users SET name=?,phone=? WHERE id=?",(name,phone,u["id"]));db.commit();db.close();flash("Profile updated.","success");return redirect(url_for("user.profile"))
 db.close();return render_template("profile.html",profile=u)
@bp.get("/dashboard")
@login_required
@roles("user")
def dashboard():
 db=get_db(current_app.config["DATABASE"]);items=[dict(r) for r in db.execute("SELECT * FROM service_requests WHERE user_id=? ORDER BY id DESC",(current_user()["id"],))];db.close();return render_template("dashboard.html",items=items)
@bp.get("/history")
@login_required
@roles("user")
def history():
 db=get_db(current_app.config["DATABASE"]);items=[dict(r) for r in db.execute("SELECT sr.*,f.rating,f.comment FROM service_requests sr LEFT JOIN feedback f ON f.request_id=sr.id WHERE sr.user_id=? AND sr.status='Completed' ORDER BY sr.updated_at DESC",(current_user()["id"],))];db.close();return render_template("history.html",items=items)
