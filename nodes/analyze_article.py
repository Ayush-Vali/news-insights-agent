import asyncio

from dotenv import load_dotenv
from langchain_core.output_parsers import PydanticOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langgraph.types import Command

from models import LLMArticleInsight


load_dotenv()

model = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.2,
)




parser = PydanticOutputParser(pydantic_object=LLMArticleInsight)

prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """You are a news analyst.
The user searched for a specific topic/query. Analyze each article in relation to that query.

The urgency_score represents RELEVANCE to the user's query, not how urgent the news itself is.
Scoring:
- 9-10: Directly about the query and provides substantial relevant information.
- 7-8: Strongly related, but not entirely focused on the query.
- 4-6: Has a meaningful connection, but the query is not a major focus.
- 1-3: Has little connection to the query.
- 1: Essentially unrelated.

Do not give a high score merely because the article is important, recent, or contains a keyword.
Summarize accurately and identify the main topics.

{format_instructions}""",
        ),
        (
            "human",
            """User query:
{userQuery}

Article:
{article}""",
        ),
    ]
).partial(format_instructions=parser.get_format_instructions())


async def analyze_article(article, state):
    chain = prompt | model | parser
    insight = await chain.ainvoke(
        {
            "article": article.content[:500],
            "userQuery": state["query"],
        }
    )
    return insight.model_dump()


async def final_json(state):
    try:
        good_articles = [
            article
            for article in state["articles"]
            if article.fetch_status == "success" and article.content.strip()
        ]

        if not good_articles:
            return {"error": "All articles failed to fetch or contained no readable text."}

        results = await asyncio.gather(
            *(analyze_article(article, state) for article in good_articles),
    return_exceptions=True,
        )
        insights = [r for r in results if not isinstance(r, Exception)]
        failures = [r for r in results if isinstance(r, Exception)]

        # Systemic failure: everything died 
        if not insights:
            return Command(update={"error": f"Article analysis failed: {failures[0]}"}, goto="error")

        # Partial failure: return what worked
        return {"insights": sorted(insights, key=lambda i: i["urgency_score"], reverse=True)}
    
    # except Exception as exc:
    #     return {"error": str(exc)}
    except Exception as e:
        return Command(update={"error": str(e)}, goto="error" )

