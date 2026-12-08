import os
from werkzeug.security import generate_password_hash
from app.db import get_db, init_db
from config import Config
email=os.environ.get("ADMIN_EMAIL","admin@localservice.test").lower()
password=os.environ.get("ADMIN_PASSWORD")
if not password: raise SystemExit("Set ADMIN_PASSWORD before running this script.")
if len(password)<8: raise SystemExit("Use at least eight characters.")
init_db(Config.DATABASE)
db=get_db(Config.DATABASE)
existing=db.execute("SELECT id FROM users WHERE email=?",(email,)).fetchone()
if existing: print("Administrator account already exists.")
else:
 db.execute("INSERT INTO users(name,email,phone,password_hash,role) VALUES(?,?,?,?, 'admin')",("System Administrator",email,"0000000000",generate_password_hash(password)));db.commit();print(f"Administrator account created for {email}")
db.close()
