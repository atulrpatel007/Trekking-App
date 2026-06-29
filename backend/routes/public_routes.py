from controllers.public_controller import index, trek_detail_public

def register_public_routes(app):
    app.add_url_rule("/", "index", index)
    app.add_url_rule("/trek/<int:trek_id>", "trek_detail_public", trek_detail_public)
