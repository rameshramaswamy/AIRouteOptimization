import logging
import json
from langchain.prompts import ChatPromptTemplate
from langchain.schema.output_parser import StrOutputParser
from src.core.llm_factory import LLMFactory
from src.core.vector_store import KnowledgeBase
from src.core.system_client import SystemClient
from src.core.cache import AICache
from src.core.memory import ConversationMemory

# Structured Logger
logger = logging.getLogger("advisor_agent")

class AdvisorAgent:
    def __init__(self):
        self.llm = LLMFactory.get_llm(temperature=0.3)
        self.kb = KnowledgeBase()
        self.system = SystemClient()
        self.cache = AICache()

    def _compress_fleet_context(self, user_query: str, trucks: list) -> str:
        """
        OPTIMIZATION: Filter fleet data based on query intent to save tokens.
        """
        query_lower = user_query.lower()
        
        # 1. Specific Entity Lookup (e.g., "Where is trk-05?")
        # Simple token matching (can be improved with Regex)
        relevant_trucks = []
        for truck in trucks:
            # Check if Truck ID or License Plate is in query
            if truck['id'].lower() in query_lower or truck['license_plate'].lower() in query_lower:
                relevant_trucks.append(truck)
        
        if relevant_trucks:
            return json.dumps(relevant_trucks, indent=2)

        # 2. General Summary (e.g., "How is the fleet doing?")
        # Instead of dumping raw rows, calculate stats
        if "summary" in query_lower or "status" in query_lower:
            stats = {"total": len(trucks), "status_counts": {}}
            for t in trucks:
                s = t.get('status', 'UNKNOWN')
                stats["status_counts"][s] = stats["status_counts"].get(s, 0) + 1
            return json.dumps(stats, indent=2)

        # 3. Default: If list is small, send all. If large, truncate.
        if len(trucks) > 10:
            return f"Total Trucks: {len(trucks)}. (List truncated to save context. Ask for specific truck ID.)"
        
        return json.dumps(trucks, indent=2)


    async def answer_query(self, user_query: str) -> str:
        # 1. Retrieve Context
        # Fetching context *before* caching check is debated, but needed if context changes rapidly.
        # For simplicity, we cache based on the *User Query* combined with *Fleet Hash*?
        # To avoid stale fleet data, we won't cache fleet-specific queries long-term, 
        # but for this iteration, we check cache on the final constructed prompt or the query.
        memory = ConversationMemory(session_id)
        chat_history = memory.get_history()        
        # 1. Gather Knowledge
        related_rules = self.kb.query_rules(user_query)
        rules_context = "\n".join([f"- {r}" for r in related_rules])

        fleet_context = "No live fleet data accessed."
        if any(w in user_query.lower() for w in ["truck", "fleet", "driver", "where", "status"]):
            trucks = await self.system.get_all_trucks()
            fleet_context = self._compress_fleet_context(user_query, trucks)

        # 2. Construct Prompt
        template = """
        You are a Logistics Operations Advisor.
        --- HISTORY ---
        {history}        
        --- OPERATIONAL GUIDELINES ---
        {rules}
        
        --- LIVE FLEET DATA ---
        {fleet}
        
        --- USER QUESTION ---
        {question}
        
        Answer based ONLY on the context above.
        """
        
        # 3. Check Cache (Optimization)
        # We cache based on the combination of query + contexts to ensure data freshness
        cache_key = f"{user_query}||{rules_context}||{fleet_context}"
        cached = self.cache.get_cached_response(cache_key)
        if cached:
            return cached

        # 4. Invoke LLM
        logger.info(f"Invoking LLM for query: {user_query}")
        
        prompt = ChatPromptTemplate.from_template(template)
        chain = prompt | self.llm | StrOutputParser()
        
        # 4. Invoke
        response = await chain.ainvoke({
            "history": chat_history,
            "rules": rules_context,
            "fleet": fleet_context,
            "question": user_query
        })

        # 5. Update Memory
        memory.add_message("user", user_query)
        memory.add_message("assistant", response)
        
        # 5. Audit Log (The "Why")
        audit_entry = {
            "query": user_query,
            "retrieved_rules": related_rules,
            "fleet_context_len": len(fleet_context),
            "response": response
        }
        logger.info(json.dumps(audit_entry))

        # 6. Cache Result
        self.cache.set_cached_response(cache_key, response)
        
        return response