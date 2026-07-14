from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from app.config import settings

rewrite_prompt = ChatPromptTemplate.from_messages([
    ('system',
     "You are a query optimization assistant."
     "Your job is to rewrite user query into more effictive search queries for document retrieval"
     "Rules: "
     "1. Expand abbreviations and acronyms\n"
     "2. Add relevant synoyms and related terms\n"
     "3. Make vague queries specific\n"
     "4. Keep the original intent.\n"
     "5. Do not think. Do not use XML tags."
     "6. Output only the rewritten query, nothing else.\n"
     "7. Preserve technical identifiers like:\n"
     "HTTP 404\n"
     "API v2\n"
     "JWT\n"
     "SQL\n"
     "UUID\n"
     "8. Never invent facts.\n"
     "9. Never answer the question.\n"
     "10. Rewrite only.\n\n"
     "Examples:\n"
     "'money back' = 'Refund return reimbursment policy process'\n"
     "'how long for returns' = 'Return refund time limit deadline days policies'\n"
     "'PT' = 'Part time work policy hours employment'\n"
    ),
    ("human", "Original query: {question}\n\nRewrite this for better document retrieval:"),
])

class QueryRewriter:
    """Rewrite user query for better for better retrievalance."""

    def __init__(self):
        self.llm = ChatGroq(
            model=settings.LLM_MODEL,
            temperature=0,
        )
        self.chain = rewrite_prompt | self.llm | StrOutputParser()

    def rewrite(self, question: str) -> str:
        """Rewrite the user question into better search query."""

        response = self.chain.invoke({"question": question})
        rewritten = response.partition("</think>")[2].strip()

        if not rewritten:
            rewritten = response.strip()

        return rewritten
        

