"""
Extensions module for Fashion & Clothes Shop backend
Central place to initialize Flask extensions
"""

from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_marshmallow import Marshmallow
from flask_cors import CORS

# Database
db = SQLAlchemy()
migrate = Migrate()

# Auth & Serialization
jwt = JWTManager()
ma = Marshmallow()

# CORS
cors = CORS()


