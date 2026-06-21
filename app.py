from wtforms.validators import DataRequired
from wtforms import StringField, PasswordField, SubmitField
from flask_wtf import FlaskForm
from flask import Flask, request, render_template, flash, redirect, url_for
import flask_login
from flask_login import current_user, login_user, logout_user, login_required

from flask import Flask
import flask_login

app = Flask(__name__)
login_manager = flask_login.LoginManager()
login_manager.init_app(app)

from model import  User
import model

app.secret_key = '1145141919810'


class LoginForm(FlaskForm):
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Sign In')


def get_answer(id):
    return ["fuck", "fuck", "fuck"][id]


@app.route("/")
def slash():
    old = model.get_questions()
    return render_template("./home.html", old_questions=old)


@app.route("/send", methods=['POST'])
def sent():
    print(request.form["question"])

    return render_template("./sent.html", sent_question=request.form["question"],
                           old_questions=model.get_questions())


@app.route("/view", methods=["GET"])
def view():
    id = int(request.args.get('id', ''))
    question = model.get_questions(id)
    answer = get_answer(id)
    return render_template("view.html",
                           question=question,
                           answer=answer,
                           old_questions=model.get_questions())


@app.route("/dashboard")
def dashboard():
    return render_template("dashboard.html")


@app.route("/answer", methods=['POST'])
def answer():
    return render_template("answer.html")


@app.route('/login', methods=['GET', "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('slash'))
    form = LoginForm()
    if form.validate_on_submit():
        print('aaa')
        user = User.query.filter_by(id=1).first()
        if user is None or not user.check_password(form.password.data):
            print('Invalid username or password')
            return redirect(url_for('login'))
        login_user(user)
        return redirect(url_for('slash'))
    return render_template('login.html', title='Sign In', form=form)


@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('slash'))


if __name__ == "__main__":
    app.run(debug=True)
    
# TODO; 質問に回答するウインドウを作成

# 通知を作成
# フロントエンドをいい感じにする
