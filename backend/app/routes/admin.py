from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from ..models import SessionLocal, User, Activity
from sqlalchemy import select, func
from datetime import date, timedelta
from web3 import Web3

router = APIRouter()

class AddDataRequest(BaseModel):
    wallet_address: str

@router.post("/admin/add-data")
def add_sample_data(request: AddDataRequest):
    """Add sample data to a wallet address"""
    
    db = SessionLocal()
    
    try:
        # Ensure wallet address is checksum format
        wallet_address = Web3.to_checksum_address(request.wallet_address)
        
        # Create user if doesn't exist
        user = db.get(User, wallet_address)
        if not user:
            user = User(wallet_address=wallet_address)
            db.add(user)
            db.commit()
        
        # Check existing activities
        existing_count = db.execute(
            select(func.count(Activity.id)).where(Activity.wallet_address == wallet_address)
        ).scalar()
        
        if existing_count > 0:
            return {
                "message": f"User already has {existing_count} activities",
                "activities_added": 0,
                "total_activities": existing_count,
                "total_tokens": db.execute(
                    select(func.sum(Activity.tokens_awarded)).where(Activity.wallet_address == wallet_address)
                ).scalar() or 0
            }
        
        # Sample activities to add
        sample_activities = [
            ('run', 5, 30, 10),
            ('cycle', 15, 45, 15),
            ('swim', 1, 30, 8),
            ('walk', 3, 40, 6),
            ('yoga', 0, 60, 12),
            ('weightlifting', 0, 45, 9),
            ('run', 8, 45, 16),
            ('cycle', 25, 60, 20),
            ('swim', 2, 45, 12),
            ('walk', 5, 50, 8),
            ('run', 6, 35, 12),
            ('cycle', 20, 50, 18),
            ('yoga', 0, 45, 9),
            ('weightlifting', 0, 60, 12),
            ('run', 10, 60, 20),
        ]
        
        # Add activities for the last 15 days
        activities_added = 0
        for i, (activity_type, distance, duration, tokens) in enumerate(sample_activities):
            activity_date = date.today() - timedelta(days=i)
            
            activity = Activity(
                wallet_address=wallet_address,
                activity_type=activity_type,
                distance=distance if distance > 0 else None,
                duration=duration,
                date=activity_date,
                tokens_awarded=tokens,
                status='pending'
            )
            
            db.add(activity)
            activities_added += 1
        
        db.commit()
        
        # Get final stats
        total_activities = db.execute(
            select(func.count(Activity.id)).where(Activity.wallet_address == wallet_address)
        ).scalar()
        
        total_tokens = db.execute(
            select(func.sum(Activity.tokens_awarded)).where(Activity.wallet_address == wallet_address)
        ).scalar() or 0
        
        return {
            "message": f"Successfully added {activities_added} activities to {wallet_address}",
            "activities_added": activities_added,
            "total_activities": total_activities,
            "total_tokens": total_tokens
        }
        
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Error adding data: {str(e)}")
    finally:
        db.close()
