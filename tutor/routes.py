from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import openai
from openai import OpenAI
import os
from dotenv import load_dotenv
load_dotenv()

router = APIRouter()

api_key = os.getenv("OPENAI_API_KEY")
# Pydantic models
class Message(BaseModel):
    role: str  # Can be "user" or "assistant"
    content: str

class VideoContext(BaseModel):
    id: str
    title: str
    description: str

class ChatRequest(BaseModel):
    message: str
    history: Optional[List[Message]] = []
    videoContext: Optional[VideoContext] = None

class ChatResponse(BaseModel):
    response: str
    conversationId: str

class Conversation(BaseModel):
    id: str
    title: str
    updatedAt: str

class ConversationsResponse(BaseModel):
    conversations: List[Conversation]

# In-memory storage for conversations
conversations_db = {}

# Utility function to call OpenAI API
def call_openai_api(message: str, history: List[Message], video_context: Optional[VideoContext] = None):
    # Construct the prompt for OpenAI API
    prompt = ""
    for msg in history:
        prompt += f"{msg.role}: {msg.content}\n"
    prompt += f"user: {message}\n"

    if video_context:
        prompt += f"video context - ID: {video_context.id}, Title: {video_context.title}, Description: {video_context.description}\n"

    # response = openai.Completion.create(
    #     engine="text-davinci-002",
    #     prompt=prompt,
    #     max_tokens=150
    # )
    # response = openai.ChatCompletion.create(
    #     model="gpt-4-mini",
    #     messages=prompt,
    #     max_tokens=150
    # )

    response = client_openai.chat.completions.create(
                    model="gpt-4o-mini",
                    messages=[
                        {"role": "system", "content": "You are a helpful assistant."},
                        {"role": "user", "content": prompt},
                    ],
                )
    
    return response.choices[0].message.content
    # return response.choices[0].text.strip()

@router.post("/chat", response_model=ChatResponse)
async def chat_with_tutor(request: ChatRequest):
    conversation_id = str(len(conversations_db) + 1)
    history = request.history or []
    response = call_openai_api(request.message, history, request.videoContext)
    conversations_db[conversation_id] = {
        "id": conversation_id,
        "title": f"Conversation {conversation_id}",
        "updatedAt": "2025-03-22T09:43:47Z",
        "history": history + [Message(role="user", content=request.message), Message(role="assistant", content=response)]
    }
    return {"response": response, "conversationId": conversation_id}

@router.get("/conversations", response_model=ConversationsResponse)
async def get_conversations():
    conversations = [
        {"id": conv["id"], "title": conv["title"], "updatedAt": conv["updatedAt"]}
    for conv in conversations_db.values()]
    return {"conversations": conversations}