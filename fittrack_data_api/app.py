import os
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from fittrack_common.db import get_db
from fittrack_common.models import User, WorkoutSession, Performance, FitnessLabel
from fittrack_common.security import hash_password, verify_password, login_user, logout_user, current_user_id
from fittrack_common.init_db import init_db

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY', 'please_change_me')
# Allow SPA on WEB_PORT to talk to this API with credentials (cookies)
WEB_PORT = os.getenv('WEB_PORT', '5000')
CORS(app, supports_credentials=True, origins=[f"http://localhost:{WEB_PORT}", f"http://127.0.0.1:{WEB_PORT}"])

# Initialize DB tables on first run
init_db()

def require_auth():
    uid = current_user_id()
    if not uid:
        return None, (jsonify({'error': 'Unauthorized'}), 401)
    return uid, None

@app.post('/auth/register')
def register():
    data = request.json or {}
    email = data.get('email','').strip().lower()
    password = data.get('password','')
    first_name = data.get('first_name','')
    last_name = data.get('last_name','')
    if not email or not password:
        return jsonify({'error':'email and password required'}), 400
    with next(get_db()) as db:  # type: Session
        if db.query(User).filter_by(email=email).first():
            return jsonify({'error':'email already exists'}), 409
        user = User(email=email, password_hash=hash_password(password),
                    first_name=first_name, last_name=last_name)
        db.add(user); db.commit()
        return jsonify({'message':'registered'}), 201

@app.post('/auth/login')
def login():
    data = request.json or {}
    email = data.get('email','').strip().lower()
    password = data.get('password','')
    with next(get_db()) as db:  # type: Session
        user = db.query(User).filter_by(email=email).first()
        if not user or not verify_password(password, user.password_hash):
            return jsonify({'error':'invalid credentials'}), 401
        login_user(user.id)
        return jsonify({'message':'logged_in','user_id':user.id})

@app.post('/auth/logout')
def logout():
    logout_user()
    return jsonify({'message':'logged_out'})

@app.get('/auth/session')
def session_info():
    uid = current_user_id()
    return jsonify({'logged_in': bool(uid), 'user_id': uid})

# --- Users ---
@app.get('/users')
def list_users():
    uid, err = require_auth()
    if err: return err
    with next(get_db()) as db:
        users = db.query(User).all()
        return jsonify([{'id':u.id,'email':u.email,'first_name':u.first_name,'last_name':u.last_name,'role':u.role} for u in users])

@app.post('/users')
def create_user():
    uid, err = require_auth()
    if err: return err
    data = request.json or {}
    with next(get_db()) as db:
        u = User(email=data['email'], password_hash=hash_password(data.get('password','123456')),
                 first_name=data.get('first_name'), last_name=data.get('last_name'), role=data.get('role','staff'))
        db.add(u); db.commit()
        return jsonify({'id':u.id}), 201

@app.delete('/users/<int:user_id>')
def delete_user(user_id):
    uid, err = require_auth()
    if err: return err
    with next(get_db()) as db:
        u = db.get(User, user_id)
        if not u: return jsonify({'error':'not found'}), 404
        db.delete(u); db.commit()
        return jsonify({'message':'deleted'})

# --- Workouts ---
@app.get('/workouts')
def list_workouts():
    uid, err = require_auth()
    if err: return err
    with next(get_db()) as db:
        ws = db.query(WorkoutSession).all()
        return jsonify([{'id':w.id,'user_id':w.user_id,'date':w.date.isoformat(),'duration_min':w.duration_min,
                         'avg_heart_rate':w.avg_heart_rate,'calories_burned':w.calories_burned,'vo2max_estimate':w.vo2max_estimate,'notes':w.notes} for w in ws])

@app.post('/workouts')
def create_workout():
    uid, err = require_auth()
    if err: return err
    data = request.json or {}
    with next(get_db()) as db:
        w = WorkoutSession(user_id=data['user_id'], duration_min=data.get('duration_min',0),
                           avg_heart_rate=data.get('avg_heart_rate',0), calories_burned=data.get('calories_burned',0),
                           vo2max_estimate=data.get('vo2max_estimate',0), notes=data.get('notes'))
        db.add(w); db.commit()
        return jsonify({'id':w.id}), 201

# --- Performances ---
@app.get('/performances')
def list_performances():
    uid, err = require_auth()
    if err: return err
    with next(get_db()) as db:
        ps = db.query(Performance).all()
        return jsonify([{'id':p.id,'workout_id':p.workout_id,'metric':p.metric,'value':p.value,'unit':p.unit} for p in ps])

@app.post('/performances')
def create_performance():
    uid, err = require_auth()
    if err: return err
    data = request.json or {}
    with next(get_db()) as db:
        p = Performance(workout_id=data['workout_id'], metric=data['metric'], value=data['value'], unit=data.get('unit','kg'))
        db.add(p); db.commit()
        return jsonify({'id':p.id}), 201

if __name__ == '__main__':
    port = int(os.getenv('DATA_API_PORT', '5001'))
    app.run(host='0.0.0.0', port=port, debug=True)
