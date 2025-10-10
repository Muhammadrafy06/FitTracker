from .db import Base, engine
from .models import User, WorkoutSession, Performance, FitnessLabel

def init_db():
    Base.metadata.create_all(bind=engine)
