from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from src.agents.advisor import AdvisorAgent

router = APIRouter(prefix="/chat", tags=["Chat"])

class ChatRequest(BaseModel):
    query: str
    session_id: str = "default-session"

class ChatResponse(BaseModel):
    response: str

@router.post("/query", response_model=ChatResponse)
async def chat_query(request: ChatRequest):
    """
    Standard RAG Endpoint: Answers questions using Rules + Live Data + History.
    Returns the full response object once generation is complete.
    """
    agent = AdvisorAgent()
    try:
        # Pass the session_id to enable Conversation Memory context
        answer = await agent.answer_query(request.query, session_id=request.session_id)
        return ChatResponse(response=answer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/stream")
async def stream_chat_query(request: ChatRequest):
    """
    Streaming Endpoint: Returns tokens as they are generated (Server-Sent Events style).
    Useful for reducing perceived latency on the frontend.
    """
    agent = AdvisorAgent()

    async def event_generator():
        try:
            # We bypass the standard answer_query wrapper to access the 
            # underlying chain's .astream() method.
            # Note: This logic duplicates the context gathering in AdvisorAgent
            # for the sake of the stream generator.
            
            # 1. Setup Memory & Context
            from src.core.memory import ConversationMemory
            from langchain.schema.output_parser import StrOutputParser
            from langchain.prompts import ChatPromptTemplate
            
            memory = ConversationMemory(request.session_id)
            chat_history = memory.get_history()
            
            # Retrieve basic rules (simplified for stream speed)
            related_rules = agent.kb.query_rules(request.query)
            rules_context = "\n".join([f"- {r}" for r in related_rules])
            
            # Retrieve fleet status
            fleet_context = "Streaming: Live fleet data check skipped for speed."
            if any(w in request.query.lower() for w in ["truck", "fleet", "driver", "where", "status"]):
                raw_trucks = await agent.system.get_all_trucks()
                fleet_context = agent._compress_fleet_context(request.query, raw_trucks)

            # 2. Construct Prompt
            template = """
            You are a Logistics Operations Advisor.
            
            --- HISTORY ---
            {history}
            
            --- CONTEXT ---
            Rules: {rules}
            Fleet Status: {fleet}
            
            --- USER QUESTION ---
            {question}
            
            Answer based on Context and History.
            """
            
            prompt = ChatPromptTemplate.from_template(template)
            chain = prompt | agent.llm | StrOutputParser()
            
            full_response = ""
            
            # 3. Stream Tokens
            async for chunk in chain.astream({
                "history": chat_history,
                "rules": rules_context,
                "fleet": fleet_context,
                "question": request.query
            }):
                full_response += chunk
                yield chunk

            # 4. Save to Memory after completion
            memory.add_message("user", request.query)
            memory.add_message("assistant", full_response)

        except Exception as e:
            yield f"[Error: {str(e)}]"

    return StreamingResponse(event_generator(), media_type="text/plain")