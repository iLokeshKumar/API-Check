import pytest
from unittest.mock import AsyncMock, patch
from app.services.github_service import GitHubService

# Mock Data
MOCK_GITHUB_RESPONSE = {
    "login": "testuser",
    "name": "Test User",
    "bio": "I love testing",
    "public_repos": 10,
    "followers": 20
}

@pytest.mark.asyncio
async def test_create_profile(client):
    # Mock the GitHub Service
    with patch("app.api.routes.GitHubService.get_user_profile", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = MOCK_GITHUB_RESPONSE
        
        response = await client.post("/profiles/testuser")
        
    assert response.status_code == 201
    data = response.json()
    assert data["username"] == "testuser"
    assert data["impact_score"] == (20 * 1.5) + 10  # 30 + 10 = 40.0
    assert data["id"] is not None

@pytest.mark.asyncio
async def test_create_duplicate_profile(client):
    # 1. Create first time
    with patch("app.api.routes.GitHubService.get_user_profile", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = MOCK_GITHUB_RESPONSE
        await client.post("/profiles/testuser")
        
    # 2. Try creating again
    with patch("app.api.routes.GitHubService.get_user_profile", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = MOCK_GITHUB_RESPONSE
        response = await client.post("/profiles/testuser")
        
    assert response.status_code == 409

@pytest.mark.asyncio
async def test_get_profile(client):
    # Create first
    with patch("app.api.routes.GitHubService.get_user_profile", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = MOCK_GITHUB_RESPONSE
        await client.post("/profiles/testuser")
        
    # Read
    response = await client.get("/profiles/testuser")
    assert response.status_code == 200
    assert response.json()["username"] == "testuser"

@pytest.mark.asyncio
async def test_update_profile(client):
    # Create
    with patch("app.api.routes.GitHubService.get_user_profile", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = MOCK_GITHUB_RESPONSE
        await client.post("/profiles/testuser")
        
    # Update notes
    response = await client.put("/profiles/testuser", json={"notes": "Updated notes"})
    assert response.status_code == 200
    assert response.json()["notes"] == "Updated notes"

@pytest.mark.asyncio
async def test_delete_profile(client):
    # Create
    with patch("app.api.routes.GitHubService.get_user_profile", new_callable=AsyncMock) as mock_get:
        mock_get.return_value = MOCK_GITHUB_RESPONSE
        await client.post("/profiles/testuser")
        
    # Delete
    response = await client.delete("/profiles/testuser")
    assert response.status_code == 204
    
    # Verify gone
    response = await client.get("/profiles/testuser")
    assert response.status_code == 404
