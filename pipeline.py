from langgraph.graph import StateGraph, START, END
from state import PipelineState

from agents.researcher import researcher_agent
from agents.aligner import aligner_agent
from agents.writer import writer_agent
from agents.critic import critic_agent


def route_after_critic(state):

    if state["critique"]["verdict"] == "APPROVED":
        return END

    if state["attempt"] >= 3:
        return END

    return "writer"


def build_graph():

    builder = StateGraph(PipelineState)

    builder.add_node("researcher", researcher_agent)
    builder.add_node("aligner", aligner_agent)
    builder.add_node("writer", writer_agent)
    builder.add_node("critic", critic_agent)

    builder.add_edge(START, "researcher")
    builder.add_edge("researcher", "aligner")
    builder.add_edge("aligner", "writer")
    builder.add_edge("writer", "critic")

    builder.add_conditional_edges("critic", route_after_critic)

    return builder.compile()