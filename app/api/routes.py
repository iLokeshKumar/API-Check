from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from app.core.database import get_session
from app.models.profile import Profile, ProfileCreate, ProfileRead, ProfileUpdate
from app.services.github_service import GitHubService

router = APIRouter()

@router.post("/profiles/{username}", response_model=ProfileRead, status_code=status.HTTP_201_CREATED)
async def create_profile(
    username: str, 
    session: AsyncSession = Depends(get_session)
):
    # 1. Check if profile already exists in DB
    username = username.lower()
    statement = select(Profile).where(Profile.username == username)
    result = await session.execute(statement)
    existing_profile = result.scalar_one_or_none()
    
    if existing_profile:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Profile for '{username}' already exists. Use PUT to update."
        )

    # 2. Fetch data from GitHub
    github_service = GitHubService()
    github_data = await github_service.get_user_profile(username)

    # 3. Calculate Impact Score
    # Simple Logic: Dependencies (followers * 1.5 + public_repos)
    followers = github_data.get("followers", 0)
    public_repos = github_data.get("public_repos", 0)
    impact_score = (followers * 1.5) + public_repos

    # 4. Create Profile Object
    new_profile = Profile(
        username=github_data["login"].lower(),
        full_name=github_data.get("name"),
        bio=github_data.get("bio"),
        public_repos=public_repos,
        followers=followers,
        impact_score=impact_score
    )

    # 5. Save to DB
    session.add(new_profile)
    await session.commit()
    await session.refresh(new_profile)

    return new_profile

@router.get("/profiles/{username}", response_model=ProfileRead)
async def get_profile(
    username: str,
    session: AsyncSession = Depends(get_session)
):
    username = username.lower()
    statement = select(Profile).where(Profile.username == username)
    result = await session.execute(statement)
    profile = result.scalar_one_or_none()
    
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found in database")
    
    return profile

@router.put("/profiles/{username}", response_model=ProfileRead)
async def update_profile(
    username: str,
    profile_update: ProfileUpdate,
    session: AsyncSession = Depends(get_session)
):
    username = username.lower()
    statement = select(Profile).where(Profile.username == username)
    result = await session.execute(statement)
    profile = result.scalar_one_or_none()
    
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    if profile_update.notes is not None:
        profile.notes = profile_update.notes
    
    # Update timestamp
    from datetime import datetime
    profile.updated_at = datetime.utcnow()

    session.add(profile)
    await session.commit()
    await session.refresh(profile)
    
    return profile

@router.delete("/profiles/{username}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_profile(
    username: str,
    session: AsyncSession = Depends(get_session)
):
    username = username.lower()
    statement = select(Profile).where(Profile.username == username)
    result = await session.execute(statement)
    profile = result.scalar_one_or_none()
    
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    
    await session.delete(profile)
    await session.commit()
