from flask import Flask, request, jsonify
from flask_jwt_extended import (
    JWTManager,
    create_access_token,
    jwt_required,
    get_jwt_identity,
)
from models import db, User, Board, Task

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///taskmanager.db"
app.config["JWT_SECRET_KEY"] = "change-this-secret-in-production"

db.init_app(app)
jwt = JWTManager(app)

with app.app_context():
    db.create_all()


# ---------------------- AUTH ----------------------

@app.route("/register", methods=["POST"])
def register():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")
    role = data.get("role", "member")

    if not username or not password:
        return jsonify({"error": "username and password are required"}), 400

    if User.query.filter_by(username=username).first():
        return jsonify({"error": "username already exists"}), 409

    user = User(username=username, role=role)
    user.set_password(password)
    db.session.add(user)
    db.session.commit()

    return jsonify({"message": "user created", "user": user.to_dict()}), 201


@app.route("/login", methods=["POST"])
def login():
    data = request.get_json()
    username = data.get("username")
    password = data.get("password")

    user = User.query.filter_by(username=username).first()
    if not user or not user.check_password(password):
        return jsonify({"error": "invalid credentials"}), 401

    access_token = create_access_token(
        identity=str(user.id), additional_claims={"role": user.role}
    )
    return jsonify({"access_token": access_token, "user": user.to_dict()}), 200


# ---------------------- BOARDS ----------------------

@app.route("/boards", methods=["POST"])
@jwt_required()
def create_board():
    user_id = get_jwt_identity()
    data = request.get_json()

    if not data.get("name"):
        return jsonify({"error": "board name is required"}), 400

    board = Board(
        name=data["name"],
        description=data.get("description", ""),
        owner_id=user_id,
    )
    db.session.add(board)
    db.session.commit()
    return jsonify(board.to_dict()), 201


@app.route("/boards", methods=["GET"])
@jwt_required()
def get_boards():
    user_id = get_jwt_identity()
    boards = Board.query.filter_by(owner_id=user_id).all()
    return jsonify([b.to_dict() for b in boards]), 200


@app.route("/boards/<int:board_id>", methods=["PUT"])
@jwt_required()
def update_board(board_id):
    user_id = get_jwt_identity()
    board = Board.query.get_or_404(board_id)

    if str(board.owner_id) != str(user_id):
        return jsonify({"error": "not authorized to edit this board"}), 403

    data = request.get_json()
    board.name = data.get("name", board.name)
    board.description = data.get("description", board.description)
    db.session.commit()
    return jsonify(board.to_dict()), 200


@app.route("/boards/<int:board_id>", methods=["DELETE"])
@jwt_required()
def delete_board(board_id):
    user_id = get_jwt_identity()
    claims = request.get_json(silent=True) or {}
    board = Board.query.get_or_404(board_id)

    if str(board.owner_id) != str(user_id):
        return jsonify({"error": "not authorized to delete this board"}), 403

    db.session.delete(board)
    db.session.commit()
    return jsonify({"message": "board deleted"}), 200


# ---------------------- TASKS ----------------------

@app.route("/boards/<int:board_id>/tasks", methods=["POST"])
@jwt_required()
def create_task(board_id):
    board = Board.query.get_or_404(board_id)
    data = request.get_json()

    if not data.get("title"):
        return jsonify({"error": "task title is required"}), 400

    task = Task(
        title=data["title"],
        description=data.get("description", ""),
        status=data.get("status", "todo"),
        board_id=board.id,
        assigned_to=data.get("assigned_to"),
    )
    db.session.add(task)
    db.session.commit()
    return jsonify(task.to_dict()), 201


@app.route("/boards/<int:board_id>/tasks", methods=["GET"])
@jwt_required()
def get_tasks(board_id):
    tasks = Task.query.filter_by(board_id=board_id).all()
    return jsonify([t.to_dict() for t in tasks]), 200


@app.route("/tasks/<int:task_id>", methods=["PUT"])
@jwt_required()
def update_task(task_id):
    task = Task.query.get_or_404(task_id)
    data = request.get_json()

    task.title = data.get("title", task.title)
    task.description = data.get("description", task.description)
    task.status = data.get("status", task.status)
    task.assigned_to = data.get("assigned_to", task.assigned_to)
    db.session.commit()
    return jsonify(task.to_dict()), 200


@app.route("/tasks/<int:task_id>", methods=["DELETE"])
@jwt_required()
def delete_task(task_id):
    task = Task.query.get_or_404(task_id)
    db.session.delete(task)
    db.session.commit()
    return jsonify({"message": "task deleted"}), 200


# ---------------------- ADMIN-ONLY EXAMPLE ----------------------

@app.route("/admin/users", methods=["GET"])
@jwt_required()
def list_all_users():
    from flask_jwt_extended import get_jwt

    claims = get_jwt()
    if claims.get("role") != "admin":
        return jsonify({"error": "admin access required"}), 403

    users = User.query.all()
    return jsonify([u.to_dict() for u in users]), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)
