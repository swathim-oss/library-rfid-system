from flask import Flask, render_template, request, jsonify, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
import os

app = Flask(__name__)
if os.path.exists('config.py'):
    app.config.from_pyfile('config.py')
else:
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///library_demo.db'
    app.config['SECRET_KEY'] = 'dev'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

class Member(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(200), nullable=False)
    rfid_tag = db.Column(db.String(100), unique=True)

class Book(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(300), nullable=False)
    rfid_tag = db.Column(db.String(100), unique=True)
    available = db.Column(db.Boolean, default=True)

class Borrowing(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    member_id = db.Column(db.Integer, db.ForeignKey('member.id')) if False else db.Column(db.Integer, nullable=True)

with app.app_context():
    db.create_all()

@app.route('/')
def index():
    return 'Library RFID System - minimal'

@app.route('/api/scan', methods=['POST'])
def scan():
    data = request.get_json() or {}
    tag = data.get('tag_id')
    if not tag: return jsonify({'ok': False, 'error': 'no tag'}) ,400
    member = Member.query.filter_by(rfid_tag=tag).first()
    if member: return jsonify({'ok': True, 'entity':'member','member': {'id': member.id, 'name': member.name}})
    book = Book.query.filter_by(rfid_tag=tag).first()
    if book: return jsonify({'ok': True, 'entity':'book','book': {'id': book.id, 'title': book.title, 'available': book.available}})
    return jsonify({'ok': False, 'error': 'not found'}), 404

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)