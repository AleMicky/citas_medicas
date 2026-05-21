from flask import Blueprint
from flask_login import login_required

from app.controllers.ia_controller import IAController

ia_bp = Blueprint(
    "ia",
    __name__,
    url_prefix="/ia",
)


@ia_bp.route("/", methods=["GET", "POST"])
@login_required
def index():
    return IAController.index()
