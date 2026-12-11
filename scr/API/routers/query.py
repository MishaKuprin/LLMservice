import logging
from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from scr.API.dependencies import get_graph



router = APIRouter(prefix="/query", tags=["query"])
logger = logging.getLogger(__name__)

class UserRequest(BaseModel):
    query: str = Field(..., min_length=1)

class ResponseOut(BaseModel):
    answer: str

@router.post("",response_model=ResponseOut)
async def answer_query(user_request: UserRequest, graph=Depends(get_graph)):

    result = await graph.ainvoke({"user_query": user_request.query})

    return ResponseOut(answer=result["assistant_output"].answer)