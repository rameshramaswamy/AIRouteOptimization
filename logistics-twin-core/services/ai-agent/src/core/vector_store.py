# ChromaDB setup for RAG
import chromadb
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings

# We use a simple embedding function (or Mock if offline)
# For production, you'd use OpenAIEmbeddings or a local HuggingFace model.
# Here we use a distinct collection for our rules.

class KnowledgeBase:
    def __init__(self):
        # Persistent storage inside the container
        self.client = chromadb.PersistentClient(path="/root/.ollama/chroma_db")
        self.collection_name = "logistics_rules"
        
        # Initialize with some sample data if empty
        self._initialize_data()

    def _initialize_data(self):
        collection = self.client.get_or_create_collection(name=self.collection_name)
        if collection.count() == 0:
            print(">>> Seeding Knowledge Base with Default Rules...")
            documents = [
                "If a truck is delayed by traffic, the driver must notify the dispatcher immediately.",
                "Perishable goods (Orders starting with 'P-') cannot sit idle for more than 4 hours.",
                "Heavy rain reduces expected average speed by 20%.",
                "Drivers must take a 15-minute break every 4 hours."
            ]
            ids = [f"rule-{i}" for i in range(len(documents))]
            # Simple metadata
            metadatas = [{"source": "handbook"} for _ in documents]
            
            collection.add(
                documents=documents,
                ids=ids,
                metadatas=metadatas
            )

    def query_rules(self, query_text: str, n_results: int = 2):
        collection = self.client.get_collection(name=self.collection_name)
        results = collection.query(
            query_texts=[query_text],
            n_results=n_results
        )
        # Flatten results
        return results['documents'][0] if results['documents'] else []