import os
from flask import Flask
from config.settings import Config
from db.database import db
from middlewares.auth_middleware import login_manager
from routes import register_routes
from temp.seed import seed_data

def create_app():
    app = Flask(
        __name__,
        template_folder=Config.TEMPLATE_FOLDER,
        static_folder=Config.STATIC_FOLDER,
    )
    app.config.from_object(Config)

    os.makedirs(Config.INSTANCE_DIR, exist_ok=True)

    db.init_app(app)
    login_manager.init_app(app)

    register_routes(app)

    return app

app = create_app()

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
        seed_data()
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port, debug=False)