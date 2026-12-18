from pathlib import Path
from flask import Flask, send_from_directory
from app.config import DevelopmentConfig
from app.routes.health import health_bp
from app.routes.book import book_bp
from app.routes.author import author_bp
from app.routes.publisher import publisher_bp
from app.routes.category import category_bp
from app.routes.series import series_bp
from app.errors import register_error_handlers

def create_app(config_class:type = DevelopmentConfig):
    app = Flask(__name__)

    app.config.from_object(config_class)

    app.register_blueprint(health_bp)
    app.register_blueprint(book_bp)  
    app.register_blueprint(author_bp)
    app.register_blueprint(publisher_bp)
    app.register_blueprint(category_bp)
    app.register_blueprint(series_bp)

    register_error_handlers(app)

    frontend_dir = Path(__file__).resolve().parent.parent / "frontend"

    @app.get("/")
    def index():
        return send_from_directory(frontend_dir, "index.html")

    return app

