#!/usr/bin/env python3
"""
Add sample data to any wallet address
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.models import SessionLocal, User, Activity
from sqlalchemy import select, func
from datetime import date, datetime, timedelta
from web3 import Web3

def add_sample_data_to_wallet(wallet_address: str):
    """Add sample activities to any wallet address"""
    
    db = SessionLocal()
    
    try:
        # Ensure wallet address is checksum format
        wallet_address = Web3.to_checksum_address(wallet_address)
        print(f"Adding data to wallet: {wallet_address}")
        
        # Create user if doesn't exist
        user = db.get(User, wallet_address)
        if not user:
            user = User(wallet_address=wallet_address)
            db.add(user)
            db.commit()
            print(f"✅ Created new user: {wallet_address}")
        else:
            print(f"✅ User already exists: {wallet_address}")
        
        # Check existing activities
        existing_count = db.execute(
            select(func.count(Activity.id)).where(Activity.wallet_address == wallet_address)
        ).scalar()
        
        if existing_count > 0:
            print(f"ℹ️  User already has {existing_count} activities")
            return
        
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
        
        print(f"🎉 Successfully added {activities_added} activities!")
        print(f"   Total activities: {total_activities}")
        print(f"   Total tokens: {total_tokens}")
        
        # Show recent activities
        recent_activities = db.execute(
            select(Activity)
            .where(Activity.wallet_address == wallet_address)
            .order_by(Activity.date.desc())
            .limit(5)
        ).scalars().all()
        
        print(f"\n📊 Recent activities:")
        for activity in recent_activities:
            distance_str = f"{activity.distance}km" if activity.distance else "N/A"
            print(f"   • {activity.activity_type}: {distance_str}, {activity.duration}min, {activity.tokens_awarded} tokens")
        
    except Exception as e:
        print(f"❌ Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python add_sample_data.py <wallet_address>")
        print("Example: python add_sample_data.py 0x1234567890123456789012345678901234567890")
        sys.exit(1)
    
    wallet_address = sys.argv[1]
    add_sample_data_to_wallet(wallet_address)
