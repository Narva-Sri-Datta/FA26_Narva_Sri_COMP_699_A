from flask import Blueprint,render_template,request,redirect,url_for,flash,current_app,abort
from ..security import login_required,roles,current_user
from ..db import get_db,categories
bp=Blueprint("provider",__name__)
@bp.route("/providers/profile",methods=["GET","POST"])
@login_required
@roles("provider")
def profile():
 uid=current_user()["id"];db=get_db(current_app.config["DATABASE"]);p=db.execute("SELECT * FROM providers WHERE user_id=?",(uid,)).fetchone()
 if request.method=="POST":
  name=request.form.get("business_name","").strip();area=request.form.get("service_area","").strip();avail=request.form.get("availability","Available");selected=request.form.getlist("categories");cats=categories(current_app.config["DATABASE"])
  if not name or len(name)>120 or not area or len(area)>120 or len(request.form.get("bio",""))>2000 or not selected or avail not in ("Available","Unavailable") or not set(selected).issubset(cats):db.close();abort(400)
  db.execute("UPDATE providers SET business_name=?,service_area=?,bio=?,availability=? WHERE user_id=?",(name,area,request.form.get("bio","").strip(),avail,uid));db.execute("DELETE FROM provider_categories WHERE provider_id=?",(uid,))
  for c in set(selected):db.execute("INSERT INTO provider_categories(provider_id,category_id) SELECT ?,id FROM categories WHERE name=? AND active=1",(uid,c))
  db.commit();db.close();flash("Provider profile updated. Approval is required before receiving customer requests.","success");return redirect(url_for("provider.profile"))
 selected=[r[0] for r in db.execute("SELECT c.name FROM categories c JOIN provider_categories pc ON pc.category_id=c.id WHERE pc.provider_id=?",(uid,))];db.close();return render_template("provider_profile.html",profile=dict(p),categories=categories(current_app.config["DATABASE"]),selected=selected)
@bp.get("/provider/requests")
@login_required
@roles("provider")
def dashboard():
 uid=current_user()["id"];db=get_db(current_app.config["DATABASE"]);rows=[dict(r) for r in db.execute("SELECT sr.*,u.name customer,u.phone FROM service_requests sr JOIN users u ON u.id=sr.user_id WHERE sr.provider_id=? AND EXISTS(SELECT 1 FROM providers WHERE user_id=? AND approved=1) ORDER BY sr.id DESC",(uid,uid))];p=db.execute("SELECT approved FROM providers WHERE user_id=?",(uid,)).fetchone();db.close();return render_template("provider_dashboard.html",items=rows,approved=bool(p and p[0]))
@bp.post("/provider/requests/<int:request_id>/decision")
@login_required
@roles("provider")
def decision(request_id):
 uid=current_user()["id"];action=request.form.get("action");db=get_db(current_app.config["DATABASE"])
 if action=="accept":cur=db.execute("UPDATE service_requests SET provider_id=?,status='Accepted',updated_at=CURRENT_TIMESTAMP WHERE id=? AND provider_id=? AND status='Sent to Provider' AND EXISTS(SELECT 1 FROM providers WHERE user_id=? AND approved=1 AND availability='Available') AND EXISTS(SELECT 1 FROM provider_categories pc JOIN categories c ON c.id=pc.category_id WHERE pc.provider_id=service_requests.provider_id AND c.name=service_requests.final_category AND c.active=1)",(uid,request_id,uid,uid))
 elif action=="reject":cur=db.execute("UPDATE service_requests SET provider_id=NULL,status='Rejected',updated_at=CURRENT_TIMESTAMP WHERE id=? AND provider_id=? AND status='Sent to Provider' AND EXISTS(SELECT 1 FROM providers WHERE user_id=? AND approved=1)",(request_id,uid,uid))
 else:db.close();abort(400)
 db.commit();db.close()
 if not cur.rowcount:abort(400)
 return redirect(url_for("provider.dashboard"))
@bp.post("/provider/requests/<int:request_id>/status")
@login_required
@roles("provider")
def status(request_id):
 status=request.form.get("status");notes=request.form.get("provider_notes","").strip()
 if status not in ("In Progress","Completed") or len(notes)>2000 or (status=="Completed" and not notes):abort(400)
 db=get_db(current_app.config["DATABASE"]);cur=db.execute("UPDATE service_requests SET status=?,provider_notes=?,updated_at=CURRENT_TIMESTAMP WHERE id=? AND provider_id=? AND status IN ('Accepted','In Progress') AND NOT (status='In Progress' AND ?='In Progress') AND EXISTS(SELECT 1 FROM providers WHERE user_id=? AND approved=1)",(status,notes,request_id,current_user()["id"],status,current_user()["id"]));db.commit();db.close()
 if not cur.rowcount:abort(400)
 flash("Service status updated.","success");return redirect(url_for("provider.dashboard"))
@bp.get("/provider/history")
@login_required
@roles("provider")
def history():
 db=get_db(current_app.config["DATABASE"]);items=[dict(r) for r in db.execute("SELECT sr.*,u.name customer,f.rating,f.comment FROM service_requests sr JOIN users u ON u.id=sr.user_id LEFT JOIN feedback f ON f.request_id=sr.id WHERE sr.provider_id=? AND sr.status='Completed' ORDER BY sr.updated_at DESC",(current_user()["id"],))];db.close();return render_template("history.html",items=items)
