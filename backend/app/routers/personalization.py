from fastapi import APIRouter, Depends, BackgroundTasks
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List

from app.database import get_db
from app.models import User
from app.schemas import PersonalizedSuggestion, UserPreferenceUpdate, UserPreferenceResponse
from app.auth import get_current_active_user
from app.personalization import PersonalizationEngine
from app.websocket import manager
from sqlalchemy import select
from app.models import UserPreference

router = APIRouter(prefix="/api/personalization", tags=["personalization"])
personalization_engine = PersonalizationEngine()


@router.get("/suggestions", response_model=List[PersonalizedSuggestion])
async def get_personalized_suggestions(
    limit: int = 5,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get personalized trading suggestions"""
    
    suggestions = await personalization_engine.generate_suggestions(
        user_id=current_user.id,
        db=db,
        limit=limit
    )
    
    # Send suggestions via WebSocket
    for suggestion in suggestions:
        background_tasks.add_task(
            manager.send_personalized_suggestion,
            user_id=current_user.id,
            suggestion=suggestion.dict()
        )
    
    return suggestions


@router.get("/behavior")
async def get_user_behavior(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user trading behavior analysis"""
    
    behavior = await personalization_engine.analyze_user_behavior(
        user_id=current_user.id,
        db=db
    )
    
    return behavior


@router.get("/preferences", response_model=UserPreferenceResponse)
async def get_preferences(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Get user preferences"""
    
    result = await db.execute(
        select(UserPreference).where(UserPreference.user_id == current_user.id)
    )
    
    preferences = result.scalar_one_or_none()
    
    if not preferences:
        # Create default preferences
        preferences = UserPreference(
            user_id=current_user.id,
            risk_tolerance="MEDIUM"
        )
        db.add(preferences)
        await db.commit()
        await db.refresh(preferences)
    
    return preferences


@router.patch("/preferences", response_model=UserPreferenceResponse)
async def update_preferences(
    preferences_update: UserPreferenceUpdate,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """Update user preferences"""
    
    result = await db.execute(
        select(UserPreference).where(UserPreference.user_id == current_user.id)
    )
    
    preferences = result.scalar_one_or_none()
    
    if not preferences:
        preferences = UserPreference(user_id=current_user.id)
        db.add(preferences)
    
    # Update fields
    if preferences_update.preferred_strategies is not None:
        import json
        preferences.preferred_strategies = json.dumps(preferences_update.preferred_strategies)
    
    if preferences_update.risk_tolerance is not None:
        preferences.risk_tolerance = preferences_update.risk_tolerance
    
    if preferences_update.favorite_symbols is not None:
        import json
        preferences.favorite_symbols = json.dumps(preferences_update.favorite_symbols)
    
    if preferences_update.trading_hours is not None:
        import json
        preferences.trading_hours = json.dumps(preferences_update.trading_hours)
    
    if preferences_update.notification_preferences is not None:
        import json
        preferences.notification_preferences = json.dumps(preferences_update.notification_preferences)
    
    await db.commit()
    await db.refresh(preferences)
    
    return preferences
