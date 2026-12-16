from dotenv import load_dotenv
from langchain_tavily import TavilySearch
from langgraph.types import Command
load_dotenv()


def tavily_node(state):
    try:
        tool = TavilySearch(max_results=6, topic="news", time_range="week")
        response = tool.invoke({"query": state["query"]})
        results = response.get("results", [])

        if not results:
            return {"error": "Tavily did not find any articles for this query."}

        urls = [item["url"] for item in results if item.get("url")]
        if not urls:
            return {"error": "Tavily returned results, but no usable article URLs."}

        return {"tavily_results": results, "urls": urls}

    # except Exception as exc:
    #     return {"error": f"Tavily search failed: {exc}"}
    except Exception as e:
        return Command(update={"error": str(e)}, goto="error" )
