# Optional: run this to create toy labels or to trigger training offline
import os, random
from dotenv import load_dotenv
from sqlalchemy.orm import Session
from fittrack_common.db import get_db
from fittrack_common.models import FitnessLabel, WorkoutSession
load_dotenv()

LABELS = ['scarso','medio','buono','eccellente']

def seed_labels():
    with next(get_db()) as db:
        user_ids = {u_id for (u_id,) in db.query(WorkoutSession.user_id).all()}
        for uid in user_ids:
            if not db.query(FitnessLabel).filter_by(user_id=uid).first():
                db.add(FitnessLabel(user_id=uid, label=random.choice(LABELS)))
        db.commit()
        print("Seeded labels.")

if __name__ == "__main__":
    seed_labels()
    print("Now start ML API and POST /train to build the model.")
