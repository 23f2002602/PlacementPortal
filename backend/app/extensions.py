# extensions.py
# Creates Flask extension objects WITHOUT binding them to an app yet.
# They are initialized later inside create_app() using the init_app() pattern.
# This avoids the circular-import problem common in Flask apps.

from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_caching import Cache
from flask_mail import Mail
from flask_cors import CORS

db   = SQLAlchemy()   # Database ORM
jwt  = JWTManager()  # JSON Web Tokens for auth
cache = Cache()       # Simple in-memory caching
mail = Mail()         # Email sending
cors = CORS()         # Allow frontend (port 5173) to call backend (port 5000)
