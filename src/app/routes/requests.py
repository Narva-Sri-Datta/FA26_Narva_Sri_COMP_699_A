from flask import Blueprint,render_template,request,redirect,url_for,flash,current_app,abort
from ..security import login_required,roles,current_user
from ..db import get_db,categories
from ..matching import find_providers
bp=Blueprint("requests",__name__)
@bp.route("/requests/new",methods=["GET","POST"])
@login_required
@roles("user")
def new():
 cats=categories(current_app.config["DATABASE"])
 if request.method=="GET":return render_template("new_request.html",categories=cats)
 desc=request.form.get("description","").strip();chosen=request.form.get("category","").strip();item=request.form.get("item_details","").strip();area=request.form.get("service_area","").strip()
 if not 8<=len(desc)<=1000 or (chosen and chosen not in cats):flash("Enter a description between 8 and 1,000 characters and choose a valid category.","error");return render_template("new_request.html",categories=cats),400
 predicted,score=current_app.extensions["problem_classifier"].predict(desc);final=chosen or (predicted if predicted in cats and score>=0.35 else "")
 if not area or len(area)>120 or len(item)>250:abort(400)
 if request.form.get("confirm")!="1":
  return render_template("confirm_request.html",description=desc,item_details=item,service_area=area,predicted=predicted,score=score,final=final,categories=cats)
 if not chosen or final not in cats:abort(400)
 db=get_db(current_app.config["DATABASE"]);cur=db.execute("INSERT INTO service_requests(user_id,description,item_details,service_area,predicted_category,final_category,confidence) VALUES(?,?,?,?,?,?,?)",(current_user()["id"],desc,item,area,predicted,final,score));rid=cur.lastrowid;db.commit();db.close();flash(f"Request submitted. Suggested category: {predicted}.","success");return redirect(url_for("requests.detail",request_id=rid))
@bp.get("/requests/<int:request_id>")
@login_required
def detail(request_id):
 u=current_user();db=get_db(current_app.config["DATABASE"]);r=db.execute("SELECT sr.*,u.name customer,p.business_name,pu.phone provider_phone FROM service_requests sr JOIN users u ON u.id=sr.user_id LEFT JOIN providers p ON p.user_id=sr.provider_id LEFT JOIN users pu ON pu.id=sr.provider_id WHERE sr.id=?",(request_id,)).fetchone()
 if not r:db.close();abort(404)
 if u["role"]=="provider" and not db.execute("SELECT 1 FROM providers WHERE user_id=? AND approved=1",(u["id"],)).fetchone():db.close();abort(403)
 if (u["role"]=="user" and r["user_id"]!=u["id"]) or (u["role"]=="provider" and r["provider_id"]!=u["id"]):db.close();abort(403)
 fb=db.execute("SELECT * FROM feedback WHERE request_id=?",(request_id,)).fetchone();db.close();matches=find_providers(current_app.config["DATABASE"],r["final_category"],r["service_area"]) if u["role"]=="user" and not r["provider_id"] and r["status"] in ("Submitted","Rejected") else []
 return render_template("request_detail.html",item=dict(r),matches=matches,feedback=dict(fb) if fb else None,categories=categories(current_app.config["DATABASE"]))
@bp.post("/requests/<int:request_id>/category")
@login_required
@roles("user")
def category(request_id):
 cat=request.form.get("category","");db=get_db(current_app.config["DATABASE"]);cur=db.execute("UPDATE service_requests SET final_category=?,updated_at=CURRENT_TIMESTAMP WHERE id=? AND user_id=? AND status IN ('Submitted','Rejected') AND EXISTS(SELECT 1 FROM categories WHERE name=? AND active=1)",(cat,request_id,current_user()["id"],cat));db.commit();db.close()
 if not cur.rowcount:abort(400)
 return redirect(url_for("requests.detail",request_id=request_id))
@bp.post("/requests/<int:request_id>/send/<int:provider_id>")
@login_required
@roles("user")
def send(request_id,provider_id):
 db=get_db(current_app.config["DATABASE"]);valid=db.execute("SELECT 1 FROM service_requests sr JOIN provider_categories pc ON pc.provider_id=? JOIN categories c ON c.id=pc.category_id JOIN providers p ON p.user_id=pc.provider_id JOIN users u ON u.id=p.user_id WHERE sr.id=? AND sr.user_id=? AND sr.final_category=c.name AND c.active=1 AND p.approved=1 AND p.availability='Available' AND u.active=1 AND (sr.service_area='' OR lower(trim(p.service_area))=lower(trim(sr.service_area)))",(provider_id,request_id,current_user()["id"])).fetchone()
 if not valid:db.close();abort(400)
 cur=db.execute("UPDATE service_requests SET provider_id=?,status='Sent to Provider',updated_at=CURRENT_TIMESTAMP WHERE id=? AND user_id=? AND provider_id IS NULL AND status IN ('Submitted','Rejected')",(provider_id,request_id,current_user()["id"]));db.commit();db.close()
 if not cur.rowcount:abort(400)
 flash("Request sent to provider.","success");return redirect(url_for("requests.detail",request_id=request_id))
@bp.post("/requests/<int:request_id>/cancel")
@login_required
@roles("user")
def cancel(request_id):
 db=get_db(current_app.config["DATABASE"]);cur=db.execute("UPDATE service_requests SET status='Cancelled',updated_at=CURRENT_TIMESTAMP WHERE id=? AND user_id=? AND status IN ('Submitted','Sent to Provider','Accepted','Rejected')",(request_id,current_user()["id"]));db.commit();db.close()
 if not cur.rowcount:abort(400)
 return redirect(url_for("user.dashboard"))
@bp.post("/requests/<int:request_id>/feedback")
@login_required
@roles("user")
def feedback(request_id):
 try:rating=int(request.form.get("rating","0"))
 except ValueError:rating=0
 comment=request.form.get("comment","").strip()
 if rating not in range(1,6) or len(comment)>2000:abort(400)
 db=get_db(current_app.config["DATABASE"]);valid=db.execute("SELECT 1 FROM service_requests WHERE id=? AND user_id=? AND status='Completed'",(request_id,current_user()["id"])).fetchone()
 if not valid:db.close();abort(400)
 try:db.execute("INSERT INTO feedback(request_id,user_id,rating,comment) VALUES(?,?,?,?)",(request_id,current_user()["id"],rating,comment));db.commit()
 except Exception:db.rollback();db.close();abort(400)
 db.close();flash("Thank you for your feedback.","success");return redirect(url_for("requests.detail",request_id=request_id))
