from langgraph.graph import StateGraph, START, END

from models import ArticleState
from nodes.tavily import tavily_node
from nodes.article_fetch import fetch_all_node
from nodes.analyze_article import final_json


def error_node(state: ArticleState):
    return {"error": state.get("error", "An unexpected workflow error occurred.")}

builder = StateGraph(ArticleState)

builder.add_node("tavily", tavily_node)
builder.add_node("fetch", fetch_all_node)
builder.add_node("analyze", final_json)
builder.add_node("error", error_node)


builder.add_edge(START,"tavily")

builder.add_edge("tavily","fetch")

builder.add_edge("fetch","analyze")

builder.add_edge("analyze",END)

builder.add_edge("error",END)

graph = builder.compile()


### If need to watch connection via graph ##
# def route_after_tavily(state: ArticleState):
#     return "error" if state.get("error") else "fetch"


# def route_after_fetch(state: ArticleState):
#     return "error" if state.get("error") else "analyze"


# def route_after_analyze(state: ArticleState):
#     return "error" if state.get("error") else END

# builder.add_edge(START, "tavily")
# builder.add_conditional_edges(
#     "tavily",
#     route_after_tavily,
#     {"fetch": "fetch", "error": "error"},
# )
# builder.add_conditional_edges(
#     "fetch",
#     route_after_fetch,
#     {"analyze": "analyze", "error": "error"},
# )
# builder.add_conditional_edges(
#     "analyze",
#     route_after_analyze,
#     {"error": "error", END: END},
# )
# builder.add_edge("error", END)





