from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from .db import Base

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    first_name = Column(String(100))
    last_name = Column(String(100))
    role = Column(String(50), default='staff')  # staff, admin
    created_at = Column(DateTime, default=datetime.utcnow)
    workouts = relationship('WorkoutSession', back_populates='user', cascade='all, delete-orphan')

class WorkoutSession(Base):
    __tablename__ = 'workout_sessions'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    date = Column(DateTime, default=datetime.utcnow)
    duration_min = Column(Float, default=0.0)
    avg_heart_rate = Column(Float, default=0.0)
    calories_burned = Column(Float, default=0.0)
    vo2max_estimate = Column(Float, default=0.0)
    notes = Column(String(500))
    user = relationship('User', back_populates='workouts')
    performances = relationship('Performance', back_populates='workout', cascade='all, delete-orphan')

class Performance(Base):
    __tablename__ = 'performances'
    id = Column(Integer, primary_key=True)
    workout_id = Column(Integer, ForeignKey('workout_sessions.id'), nullable=False)
    metric = Column(String(100), nullable=False)  # e.g., 'bench_press_1RM', 'squat_1RM'
    value = Column(Float, nullable=False)
    unit = Column(String(20), default='kg')
    created_at = Column(DateTime, default=datetime.utcnow)
    workout = relationship('WorkoutSession', back_populates='performances')

# For ML labeling (optional ground truth, if you have it)
class FitnessLabel(Base):
    __tablename__ = 'fitness_labels'
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, unique=True)
    label = Column(String(20), nullable=False)  # 'scarso','medio','buono','eccellente'
