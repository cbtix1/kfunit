from flask import Blueprint, render_template, request
from kfunit.web.app import app

view = Blueprint("view", __name__)

@view.route('/')
def title_screen():
    return render_template("title-screen.html")

@view.route('/cook-page')
def cook_page():
    return render_template("cook-page.html", cook_page=app.model_cook_page)

@view.route('/cook-page/status')
def cook_page_status():
    return render_template("cook-page-status.html", cook_page=app.model_cook_page)

@view.route('/cook-page/recipe-view')
def cook_page_recipe_view():
    return render_template("cook-page-recipe-view.html", cook_page=app.model_cook_page)

@view.route('/space-page')
def space_page():
    app.update_space_page()
    return render_template("space-page.html", model_space_page=app.model_space_page)

@view.route('/space-page/total-view')
def space_page_total_view():
    return render_template("space-page-total-view.html", model_space_page=app.model_space_page)

@view.route('/position-indicator')
def position_indicator():
    return render_template("position-indicator.html", model_space_page=app.model_space_page)

@view.route('/recipe-page')
def recipe_page():
    return render_template("recipe-page.html")

@view.route('/time-page', methods=['GET', 'POST'])
def time_page():
    # if method is get
    if request.method == 'GET':
        return render_template("time-page.html", model_time_page=app.model_time_page)

    if request.method == 'POST':
        action = request.values.get("action")
        if action == "add_time":
            seconds = int(request.values.get("seconds", 0))
            app.time_add(seconds)
        elif action == "play":
            app.time_play()
        elif action == "stop":
            app.time_stop()
        return render_template("time-page.html", model_time_page=app.model_time_page)

    # if method is not get, return 405 Method Not Allowed
    return "Method Not Allowed", 405
