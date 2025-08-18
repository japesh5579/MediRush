import os
import logging

from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase
from werkzeug.middleware.proxy_fix import ProxyFix

# Configure logging
logging.basicConfig(level=logging.DEBUG)

class Base(DeclarativeBase):
    pass

db = SQLAlchemy(model_class=Base)

# create the app
app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1) # needed for url_for to generate with https

# configure the database, relative to the app instance folder
app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get("DATABASE_URL", "sqlite:///medicine_store.db")
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_recycle": 300,
    "pool_pre_ping": True,
}
app.config["PERMANENT_SESSION_LIFETIME"] = 86400 * 30  # 30 days

# File upload configuration
app.config['UPLOAD_FOLDER'] = 'static/uploads/prescriptions'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

# initialize the app with the extension
db.init_app(app)

with app.app_context():
    # Make sure to import the models here or their tables won't be created
    import models  # noqa: F401
    
    db.create_all()
    
    # Create admin users if they don't exist
    admin_accounts = [
        {'username': 'admin', 'email': 'admin@medirush.com', 'phone': '+919914850758', 'password': 'admin123'},
        {'username': 'manager', 'email': 'manager@medirush.com', 'phone': '+919914850759', 'password': 'manager123'},
        {'username': 'supervisor', 'email': 'supervisor@medirush.com', 'phone': '+919914850760', 'password': 'super123'},
        {'username': 'owner', 'email': 'owner@medirush.com', 'phone': '+919914850761', 'password': 'owner123'},
    ]
    
    for admin_data in admin_accounts:
        admin = models.User.query.filter_by(username=admin_data['username'], is_admin=True).first()
        if not admin:
            from werkzeug.security import generate_password_hash
            admin_user = models.User()
            admin_user.username = admin_data['username']
            admin_user.email = admin_data['email']
            admin_user.phone_number = admin_data['phone']
            admin_user.password_hash = generate_password_hash(admin_data['password'])
            admin_user.is_admin = True
            admin_user.phone_verified = True  # Admin accounts pre-verified
            db.session.add(admin_user)
            logging.info(f"Admin user created (username: {admin_data['username']}, password: {admin_data['password']})")
    
    db.session.commit()

# Import routes after app initialization
import routes  # noqa: F401
