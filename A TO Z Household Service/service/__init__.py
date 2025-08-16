from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import LoginManager

app = Flask(__name__)
app.config["SECRET_KEY"]="'9a192a641e14e29c426ff222'"

bcrypt=Bcrypt(app)

login_manager=LoginManager(app)

app.config["SQLALCHEMY_DATABASE_URI"]="sqlite:///service.db"
db=SQLAlchemy(app)

from service import routes


