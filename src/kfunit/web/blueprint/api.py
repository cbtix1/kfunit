from flask import Blueprint, jsonify, request
from kfunit.web.app import app
from kfunit.web.blueprint.view import cook_page_recipe_view

api = Blueprint("api", __name__)

@api.route('/api/cli', methods=['POST'])
def invoke_cli():
    data = request.get_json(silent=True)
    if not isinstance(data, dict) or not isinstance(data.get("args"), list):
        return jsonify({"status": "error", "message": "JSON body must contain an args array."}), 400

    arguments = data["args"]
    if not all(isinstance(argument, (str, int)) and not isinstance(argument, bool) for argument in arguments):
        return jsonify({"status": "error", "message": "Each argument must be a string or integer."}), 400

    response = app.invoke_cli(arguments)
    http_status = response.pop("http_status")
    return jsonify(response), http_status

@api.route('/api/mola/down', methods=['POST'])
def mola_down():
    preset = int(request.values.get("preset", 1))
    turn = int(request.values.get("turn", 85))
    app.mola_down(preset, turn)
    return jsonify({"status": "success"}), 200

@api.route('/api/mola/up', methods=['POST'])
def mola_up():
    preset = int(request.values.get("preset", 1))
    turn = int(request.values.get("turn", 85))
    app.mola_up(preset, turn)
    return jsonify({"status": "success"}), 200

@api.route('/api/mola/home', methods=['POST'])
def mola_home():
    app.mola_home()
    return jsonify({"status": "success"}), 200

@api.route('/api/mola/zshake', methods=['POST'])
def mola_zshake():
    preset = int(request.values.get("preset", 3))
    count = int(request.values.get("count", 3))
    set = int(request.values.get("set", 2))
    app.mola_zshake(preset, count, set)
    return jsonify({"status": "success"}), 200

@api.route('/api/mola/zshake-off', methods=['POST'])
def mola_zshake_off():
    preset = int(request.values.get("preset", 3))
    app.mola_zshake_off(preset)
    return jsonify({"status": "success"}), 200

@api.route('/api/ctx/get', methods=['POST'])
def get_app_context():
    path: str = request.json.get("path")
    value = app.general_get(path)
    return jsonify({
        "value": value
    }), 200

@api.route('/api/ctx/set', methods=['POST'])
def set_app_context():
    path: str = request.json.get("path")
    value = request.json.get("value")
    success, old_value, new_value = app.general_set(path, value)
    if success:
        return jsonify({
            "old": old_value,
            "new": new_value
        }), 200
    else:
        return jsonify({"status": "error", "message": "Failed to set value."}), 400

@api.route('/api/ctx/gets', methods=['POST'])
def get_app_contexts():
    ctx_structure: dict = request.json.get("ctx")
    # depth first search to fill in the values for the requested context paths.
    def fill_values(ctx_substructure, current_path=""):
        for key, value in ctx_substructure.items():
            full_path = f"{current_path}.{key}" if current_path else key
            if value is None:
                ctx_substructure[key] = app.general_get(full_path)
            elif isinstance(value, dict):
                fill_values(value, full_path)

    fill_values(ctx_structure)
    print(ctx_structure)

    return jsonify({
        "ctx": ctx_structure
    }), 200

@api.route('/api/select-recipe', methods=['POST'])
def select_recipe():
    recipe_name: str = request.values.get("recipe_name")
    print(f"Selecting recipe: {recipe_name}")
    success = app.select_recipe(recipe_name)
    if success:
        return cook_page_recipe_view(), 200
    else:
        return jsonify({"status": "error", "message": "Failed to select recipe."}), 400

@api.route('/api/movel', methods=['POST'])
def movel():
    position = int(request.values.get("position", 50))
    app.movel(position)
    return jsonify({"status": "success"}), 200
