import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

class Config():
    SECRET_KEY = os.environ.get("SESSION_SECRET", "trek-secret-key-change-in-prod")
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(BASE_DIR, "db", "trekking.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    TEMPLATE_FOLDER = os.path.join(BASE_DIR,"..","frontend","html")
    STATIC_FOLDER = os.path.join(BASE_DIR, "..","frontend","css")
    INSTANCE_DIR = os.path.join(BASE_DIR, "db")
