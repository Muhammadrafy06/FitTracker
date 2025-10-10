import os, joblib
import numpy as np
import pandas as pd
from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
from sklearn.ensemble import RandomForestClassifier
from sqlalchemy.orm import Session
from fittrack_common.db import get_db
from fittrack_common.models import User, WorkoutSession, FitnessLabel
from fittrack_common.init_db import init_db

load_dotenv()

MODEL_PATH = os.path.join(os.path.dirname(__file__), '..', 'models', 'fitness_model.pkl')
LABELS = ['scarso','medio','buono','eccellente']

app = Flask(__name__)
WEB_PORT = os.getenv('WEB_PORT', '5000')
CORS(app, origins=[f"http://localhost:{WEB_PORT}", f"http://127.0.0.1:{WEB_PORT}"])

init_db()

def _aggregate_user_features(db: Session):
    # Toy feature engineering: average per-user stats
    rows = db.query(WorkoutSession.user_id).all()
    user_ids = sorted({r[0] for r in rows})
    data = []
    for uid in user_ids:
        ws = db.query(WorkoutSession).filter_by(user_id=uid).all()
        if not ws: 
            continue
        avg_duration = np.mean([w.duration_min for w in ws])
        avg_hr = np.mean([w.avg_heart_rate for w in ws])
        avg_cals = np.mean([w.calories_burned for w in ws])
        avg_vo2 = np.mean([w.vo2max_estimate for w in ws])
        data.append({'user_id':uid, 'avg_duration':avg_duration, 'avg_hr':avg_hr, 'avg_cals':avg_cals, 'avg_vo2':avg_vo2})
    return pd.DataFrame(data)

@app.post('/train')
def train_model():
    with next(get_db()) as db:
        X = _aggregate_user_features(db)
        if X.empty:
            return jsonify({'error':'not enough data'}), 400
        labels = db.query(FitnessLabel).all()
        y_map = {l.user_id: l.label for l in labels}
        X = X[X['user_id'].isin(y_map.keys())]
        if X.empty:
            return jsonify({'error':'no labels available'}), 400
        y = X['user_id'].map(y_map)
        X = X.drop(columns=['user_id'])
        # Convert categorical labels to indices for classifier
        y_idx = y.map({k:i for i,k in enumerate(LABELS)})
        clf = RandomForestClassifier(n_estimators=200, random_state=42)
        clf.fit(X.values, y_idx.values)
        os.makedirs(os.path.dirname(MODEL_PATH), exist_ok=True)
        joblib.dump({'model':clf, 'features':list(X.columns)}, MODEL_PATH)
        return jsonify({'message':'model trained', 'features': list(X.columns)}), 200

@app.post('/predict')
def predict():
    payload = request.json or {}
    # Expect features: avg_duration, avg_hr, avg_cals, avg_vo2
    required = ['avg_duration','avg_hr','avg_cals','avg_vo2']
    if not all(k in payload for k in required):
        return jsonify({'error': f'missing features, required: {required}'}), 400
    if not os.path.exists(MODEL_PATH):
        # Fallback: simple rules-of-thumb
        s = payload.get('avg_vo2', 0)
        if s < 30: label = 'scarso'
        elif s < 40: label = 'medio'
        elif s < 50: label = 'buono'
        else: label = 'eccellente'
        return jsonify({'prediction': label, 'via':'rule-based'}), 200
    bundle = joblib.load(MODEL_PATH)
    clf = bundle['model']; feats = bundle['features']
    X = np.array([[payload.get('avg_duration',0), payload.get('avg_hr',0), payload.get('avg_cals',0), payload.get('avg_vo2',0)]])
    # Reorder if needed
    col_order = ['avg_duration','avg_hr','avg_cals','avg_vo2']
    X = X[:, [col_order.index(f) for f in feats]]
    pred_idx = clf.predict(X)[0]
    pred = ['scarso','medio','buono','eccellente'][pred_idx]
    return jsonify({'prediction': pred, 'via':'model'}), 200

if __name__ == '__main__':
    port = int(os.getenv('ML_API_PORT', '5002'))
    app.run(host='0.0.0.0', port=port, debug=True)
