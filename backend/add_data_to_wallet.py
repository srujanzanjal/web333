#!/usr/bin/env python3
"""
Add sample data to a specific wallet address
Usage: python add_data_to_wallet.py <wallet_address>
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app.models import SessionLocal, User, Activity
from datetime import date, datetime, timedelta
import random

def add_data_to_wallet(wallet_address: str):
    """Add sample activities and user data to a specific wallet"""
    
    db = SessionLocal()
    
    try:
        # Ensure wallet address is checksum format
        from web3 import Web3
        wallet_address = Web3.to_checksum_address(wallet_address)
        
        # Create or get user
        user = db.get(User, wallet_address)
        if not user:
            print(f"Creating new user: {wallet_address}")
            user = User(wallet_address=wallet_address)
            db.add(user)
            db.commit()
        else:
            print(f"User already exists: {wallet_address}")
        
        # Check existing activities
        existing_count = db.execute(
            db.query(Activity).filter(Activity.wallet_address == wallet_address).count()
        ).scalar()
        
        if existing_count > 0:
            print(f"User already has {existing_count} activities")
            response = input("Do you want to add more activities? (y/n): ")
            if response.lower() != 'y':
                print("Skipping activity creation")
                return
        
        # Activity types and their typical distances
        activity_types = [
            ("run", 5, 30),      # 5km run, 30 min
            ("cycle", 20, 60),   # 20km cycle, 60 min
            ("swim", 1, 30),     # 1km swim, 30 min
            ("walk", 3, 45),     # 3km walk, 45 min
            ("yoga", 0, 60),     # 60 min yoga
            ("weightlifting", 0, 45),  # 45 min weightlifting
            ("stretching", 0, 20),     # 20 min stretching
            ("pushups", 50, 10),       # 50 pushups, 10 min
        ]
        
        # Generate activities for the last 30 days
        activities_added = 0
        for i in range(30):
            activity_date = date.today() - timedelta(days=i)
            
            # Skip some days randomly (not every day)
            if random.random() < 0.7:  # 70% chance of activity
                activity_type, base_distance, base_duration = random.choice(activity_types)
                
                # Add some variation
                distance = base_distance + random.randint(-2, 5) if base_distance > 0 else None
                duration = base_duration + random.randint(-10, 20)
                
                # Calculate tokens (roughly 1 token per km or 1 token per 10 minutes)
                tokens = 0
                if distance:
                    tokens += max(1, int(distance * 2))  # 2 tokens per km
                tokens += max(1, int(duration / 10))  # 1 token per 10 minutes
                
                activity = Activity(
                    wallet_address=wallet_address,
                    activity_type=activity_type,
                    distance=distance,
                    duration=duration,
                    date=activity_date,
                    tokens_awarded=tokens,
                    status="pending"
                )
                
                db.add(activity)
                activities_added += 1
        
        db.commit()
        
        # Get final stats
        total_activities = db.execute(
            db.query(Activity).filter(Activity.wallet_address == wallet_address).count()
        ).scalar()
        total_tokens = db.execute(
            db.query(db.func.sum(Activity.tokens_awarded)).filter(Activity.wallet_address == wallet_address).scalar()
        ) or 0
        
        print(f"\n✅ Successfully added data to {wallet_address}")
        print(f"   Total activities: {total_activities}")
        print(f"   Total tokens: {total_tokens}")
        print(f"   Activities added: {activities_added}")
        
        # Show some recent activities
        recent_activities = db.execute(
            db.query(Activity)
            .filter(Activity.wallet_address == wallet_address)
            .order_by(Activity.date.desc())
            .limit(5)
        ).scalars().all()
        
        print(f"\nRecent activities:")
        for activity in recent_activities:
            distance_str = f"{activity.distance}km" if activity.distance else "N/A"
            print(f"   - {activity.activity_type}: {distance_str}, {activity.duration}min, {activity.tokens_awarded} tokens")
        
    except Exception as e:
        print(f"Error: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python add_data_to_wallet.py <wallet_address>")
        print("Example: python add_data_to_wallet.py 0x1234567890123456789012345678901234567890")
        sys.exit(1)
    
    wallet_address = sys.argv[1]
    add_data_to_wallet(wallet_address)
