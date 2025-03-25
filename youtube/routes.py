from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import requests
from dotenv import load_dotenv
import os
load_dotenv()
router = APIRouter()

# YouTube Data API key
# YOUTUBE_API_KEY = "your_youtube_api_key"
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY")

# Pydantic models
class Video(BaseModel):
    id: str
    title: str
    description: str
    thumbnail: str
    channelTitle: str
    publishedAt: str
    viewCount: str

class SearchResponse(BaseModel):
    videos: List[Video]
    nextPageToken: Optional[str] = None

class SuggestionResponse(BaseModel):
    suggestions: List[str]

# Utility function to call YouTube Data API
def search_youtube_videos(query: str, page_token: Optional[str] = None):
    url = "https://www.googleapis.com/youtube/v3/search"
    params = {
        "part": "snippet",
        "q": query,
        "key": YOUTUBE_API_KEY,
        "type": "video",
        "maxResults": 5,
        "pageToken": page_token
    }
    response = requests.get(url, params=params)
    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail="Failed to fetch data from YouTube API")
    return response.json()

def get_youtube_suggestions(query: str):
    url = f"https://suggestqueries.google.com/complete/search?client=youtube&ds=yt&q={query}"
    response = requests.get(url)
    if response.status_code != 200:
        raise HTTPException(status_code=response.status_code, detail="Failed to fetch suggestions from YouTube API")
    try:
        suggestions_response = response.json()
        return suggestions_response
    except requests.exceptions.JSONDecodeError as e:
        print(f"Error decoding JSON: {e}")
        print(f"Response content: {response.content}")
        raise HTTPException(status_code=500, detail="Failed to decode suggestions response from YouTube API")

@router.get("/search", response_model=SearchResponse)
async def search_videos(query: str, page: Optional[int] = 1):
    page_token = None if page == 1 else f"page_{page}"
    youtube_response = search_youtube_videos(query, page_token)
    videos = [
        Video(
            id=item["id"]["videoId"],
            title=item["snippet"]["title"],
            description=item["snippet"]["description"],
            thumbnail=item["snippet"]["thumbnails"]["default"]["url"],
            channelTitle=item["snippet"]["channelTitle"],
            publishedAt=item["snippet"]["publishedAt"],
            viewCount="N/A"  # Placeholder, actual view count would require a separate API call
        )
    for item in youtube_response.get("items", [])]
    next_page_token = youtube_response.get("nextPageToken")
    return {"videos": videos, "nextPageToken": next_page_token}

@router.get("/suggestions", response_model=SuggestionResponse)
async def get_suggestions(query: str):
    suggestions_response = get_youtube_suggestions(query)
    suggestions = suggestions_response[1] if len(suggestions_response) > 1 else []
    return {"suggestions": suggestions}

