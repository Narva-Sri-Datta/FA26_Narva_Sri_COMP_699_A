from flask import Blueprint,render_template,request,redirect,url_for,flash,session,current_app
from werkzeug.security import check_password_hash
from ..db import get_db
import sqlite3
from werkzeug.security import generate_password_hash
bp=Blueprint("auth",__name__)
@bp.route("/register",methods=["GET","POST"])
def register():
 if request.method=="GET":return render_template("register.html")
 name=request.form.get("name","").strip(); email=request.form.get("email","").strip().lower(); phone=request.form.get("phone","").strip(); password=request.form.get("password",""); role=request.form.get("role","user")
 if not name or len(name)>120 or "@" not in email or len(email)>254 or not phone or len(phone)>40 or not 8<=len(password)<=128 or role not in ("user","provider"):flash("Complete all fields. Password must contain at least 8 characters.","error");return render_template("register.html"),400
 business=request.form.get("business_name","").strip(); area=request.form.get("service_area","").strip()
 if role=="provider" and (not business or not area):flash("Business name and service area are required.","error");return render_template("register.html"),400
 db=get_db(current_app.config["DATABASE"])
 try:
  uid=db.execute("INSERT INTO users(name,email,phone,password_hash,role) VALUES(?,?,?,?,?)",(name,email,phone,generate_password_hash(password),role)).lastrowid
  if role=="provider":db.execute("INSERT INTO providers(user_id,business_name,service_area,bio) VALUES(?,?,?,?)",(uid,business,area,request.form.get("bio","").strip()))
  db.commit()
 except sqlite3.IntegrityError:db.rollback();flash("An account with this email may already exist.","error");return render_template("register.html"),400
 finally:db.close()
 session.clear();session["user_id"]=uid;flash("Account created. Provider accounts require administrator approval." if role=="provider" else "Account created.","success")
 return redirect(url_for("provider.profile") if role=="provider" else url_for("user.dashboard"))
@bp.route("/login",methods=["GET","POST"])
def login():
 if request.method=="GET":return render_template("login.html")
 db=get_db(current_app.config["DATABASE"]);u=db.execute("SELECT * FROM users WHERE email=?",(request.form.get("email","").strip().lower(),)).fetchone();db.close()
 if not u or not u["active"] or not check_password_hash(u["password_hash"],request.form.get("password","")):flash("Email or password is incorrect, or the account is inactive.","error");return render_template("login.html"),401
 session.clear();session["user_id"]=u["id"]
 return redirect(url_for({"admin":"admin.dashboard","provider":"provider.dashboard","user":"user.dashboard"}[u["role"]]))
@bp.post("/logout")
def logout():session.clear();return redirect(url_for("home"))
