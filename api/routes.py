"""API路由"""

from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from database.connection import get_db
from dialogue_manager.manager import DialogueManager
from llm.openai_llm import OpenAILLM
from models.message import MessageResponse
from models.state import DialogueState

router = APIRouter()


class ChatRequest(BaseModel):
    """聊天请求"""
    dialogue_id: int
    user_id: int
    message: str


class ChatResponse(BaseModel):
    """聊天响应"""
    dialogue_id: int
    response: str
    state: Optional[dict] = None


class DialogueStateResponse(BaseModel):
    """对话状态响应"""
    dialogue_id: int
    current_intent: str
    turn_count: int
    sentiment: float
    confusion_level: float


@router.post("/chat", response_model=ChatResponse)
async def chat(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db)
):
    """处理聊天消息"""
    llm = OpenAILLM()
    manager = DialogueManager(db, llm)

    try:
        response = await manager.process_message(
            dialogue_id=request.dialogue_id,
            user_id=request.user_id,
            user_input=request.message
        )

        state = await manager.get_dialogue_state(request.dialogue_id)

        return ChatResponse(
            dialogue_id=request.dialogue_id,
            response=response,
            state={
                "current_intent": state.current_intent.value if state else "unknown",
                "turn_count": state.turn_count if state else 0,
                "sentiment": state.sentiment if state else 0.0,
                "confusion_level": state.confusion_level if state else 0.0
            } if state else None
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


@router.get("/dialogue/{dialogue_id}/history")
async def get_history(
    dialogue_id: int,
    limit: Optional[int] = None,
    db: AsyncSession = Depends(get_db)
):
    """获取对话历史"""
    llm = OpenAILLM()
    manager = DialogueManager(db, llm)

    messages = await manager.get_dialogue_history(dialogue_id, limit)

    return {
        "dialogue_id": dialogue_id,
        "messages": [
            {
                "id": msg.id,
                "role": msg.role.value,
                "content": msg.content,
                "created_at": msg.created_at.isoformat()
            }
            for msg in messages
        ]
    }


@router.get("/dialogue/{dialogue_id}/state", response_model=DialogueStateResponse)
async def get_state(
    dialogue_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取对话状态"""
    llm = OpenAILLM()
    manager = DialogueManager(db, llm)

    state = await manager.get_dialogue_state(dialogue_id)
    if not state:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Dialogue not found"
        )

    return DialogueStateResponse(
        dialogue_id=dialogue_id,
        current_intent=state.current_intent.value,
        turn_count=state.turn_count,
        sentiment=state.sentiment,
        confusion_level=state.confusion_level
    )


@router.delete("/dialogue/{dialogue_id}")
async def clear_dialogue(
    dialogue_id: int,
    db: AsyncSession = Depends(get_db)
):
    """清空对话"""
    llm = OpenAILLM()
    manager = DialogueManager(db, llm)

    await manager.clear_dialogue(dialogue_id)

    return {"message": "Dialogue cleared successfully"}


@router.post("/dialogue/{dialogue_id}/reset")
async def reset_manager(db: AsyncSession = Depends(get_db)):
    """重置对话管理器"""
    llm = OpenAILLM()
    manager = DialogueManager(db, llm)
    await manager.reset()
    return {"message": "Manager reset successfully"}
