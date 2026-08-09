import os
import datetime
import re
from flask import Flask, jsonify
from flask_cors import CORS
from models.models import db, User
from werkzeug.security import generate_password_hash
from flask import Blueprint
from flask_jwt_extended import JWTManager
from celery_app import make_celery
from cache import cache

from routes.common import api_bp
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.student import student_bp
from routes.company import company_bp
from routes.file_upload import file_bp

def create_app():
    app = Flask(__name__)
    local_origin_pattern = re.compile(r"^https?://(localhost|127\.0\.0\.1)(:\d+)?$")
    
    CORS(
        app,
        resources={
            r"/api/*": {
                "origins": [local_origin_pattern],
                "allow_headers": ["Content-Type", "X-CSRF-TOKEN"],
                "methods": ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
            }
        },
        supports_credentials=True,
    )

    basedir = os.path.abspath(os.path.dirname(__file__))
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'database.sqlite3')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    db.init_app(app)
    app.config["JWT_SECRET_KEY"] = "super-secret-key"  
    app.config['JWT_TOKEN_LOCATION'] = ['cookies']
    app.config['JWT_ACCESS_SECURE'] = False
    app.config['JWT_COOKIE_SECURE'] = False
    app.config['JWT_COOKIE_SAMESITE'] = 'Lax'
    app.config['JWT_COOKIE_CSRF_PROTECT'] = True
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = datetime.timedelta(hours=1)
    app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024
    jwt = JWTManager(app)

    app.config["CACHE_TYPE"] = "RedisCache"
    app.config["CACHE_REDIS_URL"] = "redis://localhost:6379/0"
    cache.init_app(app)


    with app.app_context():
        db.create_all()
        admin = User.query.filter_by(role='admin').first()
        
        if not admin:
            print("No admin user found. Generating default admin automatically...")
            hashed_password = generate_password_hash('admin123')
            
            admin_user = User(
                username='admin',
                email='admin@placement.local',
                password_hash=hashed_password,
                role='admin',
                is_active=True
            ) 
            
            db.session.add(admin_user)
            db.session.commit()
            print("Success! Admin created. (Username: admin, Password: admin123)")
        else:
            if not admin.email:
                admin.email = 'admin@placement.local'
                db.session.commit()
            print("Database connected. Admin user already exists.")

    app.register_blueprint(api_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(student_bp)
    app.register_blueprint(company_bp)
    app.register_blueprint(file_bp)
    
    return app


app = create_app()
celery = make_celery(app)
setattr(app, "celery", celery)
app.extensions['celery'] = celery



if __name__ == '__main__':
    app.run(debug=True, port=5000)