# Logic to turn text into JSON Ordersimport json
from langchain.prompts import ChatPromptTemplate
from langchain.output_parsers import PydanticOutputParser
from src.core.llm_factory import LLMFactory, get_llm
from src.domain.schemas import ExtractedOrder

class OrderExtractor:
    def __init__(self):
        self.llm = LLMFactory.get_extraction_llm() 
        self.parser = PydanticOutputParser(pydantic_object=ExtractedOrder)

    async def extract_from_text(self, raw_text: str) -> ExtractedOrder:
        # Define the Prompt
        template = """
        You are a Logistics AI Assistant. extract order details from the following email/text.
        
        Extract the Pickup location, Delivery location, Weight, and Time Windows.
        If coordinates are provided, extract them. If only address is provided, keep lat/lon null.
        
        Input Text:
        {text}
        
        {format_instructions}
        """

        prompt = ChatPromptTemplate.from_template(template)

        # Build Chain
        chain = prompt | self.llm | self.parser

        # Execute
        try:
            result = await chain.ainvoke({
                "text": raw_text,
                "format_instructions": self.parser.get_format_instructions()
            })
            return result
        except Exception as e:
            # Fallback for parsing errors (common with smaller LLMs)
            print(f"LLM Extraction Failed: {e}")
            raise ValueError("Could not interpret order details.")