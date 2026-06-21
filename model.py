from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from abc import ABC, abstractmethod
import os
from flask_login import UserMixin
from app import app, login_manager

# 1. Flaskアプリの初

# --- SQLiteの設定 ---
# 実行ファイルと同じ場所に 'database.db' という名前で保存します
basedir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(basedir, 'database.db')

# URIは 'sqlite:///' (スラッシュ3つ) で始めます
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# SQLAlchemyオブジェクトの作成
db = SQLAlchemy(app)

# 2. データベースモデルの定義

class User(UserMixin, db.Model):
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    password_hash = db.Column(db.String(128))

    def __repr__(self):
        return f'<User {self.username}>'

    def set_password(self, password_text):
        # パスワードをハッシュ化して保存用変数に代入
        hashed_password = generate_password_hash(password_text)
        self.password_hash = hashed_password

    def check_password(self, password_text):
        # 入力値と保存されたハッシュを照合
        is_match = check_password_hash(self.password_hash, password_text)
        return is_match


@login_manager.user_loader
def load_user(id):
    return User.query.get(int(id))

# 2. データベースモデルの定義

class Question(db.Model):
    __tablename__ = 'questions'
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.Text, nullable=False, default="")


def get_questions(target_id: None | int = None):
    # --- 全件取得の処理 ---
    if target_id is None:
        # 1. 実行する命令（クエリ）を作る
        select_all_command = db.select(Question)

        # 2. データベースから全てのレコードを拾ってくる
        database_result = db.session.execute(select_all_command)
        all_records = database_result.scalars().all()

        # 3. 質問文だけのリストを作成する
        question_text_list = []
        for record in all_records:
            content = record.question_content
            question_text_list.append(content)

        return question_text_list

    # --- ID指定取得の処理 ---
    else:
        # 1. 探したい次のIDを決める
        next_id_value = target_id + 1

        # 2. IDが一致するものを1件だけ探す命令を作る
        filter_condition = (Question.id == next_id_value)
        select_single_command = db.select(Question).where(filter_condition)

        # 3. データベースに問い合わせる
        query_execution = db.session.execute(select_single_command)
        single_record = query_execution.scalar_one_or_none()

        # 4. データが見つからない場合はNoneを返す
        if single_record is None:
            return None

        # 5. 質問文の文字列を返す
        found_text = single_record.question_content
        return found_text


with app.app_context():
    db.create_all()


"""
# 4. 動作確認用の処理
with app.app_context():
    # テーブル作成
    db.create_all()

    # サンプルデータの投入
    q1 = Question(question="好きな食べ物は？")#type:ignore
    q2 = Question(question="趣味は何ですか？")#type:ignore
    db.session.add_all([q1, q2])
    db.session.commit()

    # Modelを使ってデータを取得
    logic = Model()
    print(f"全件: {logic.get_questions()}")
    print(f"ID 1の次: {logic.get_questions(target_id=1)}")
"""
