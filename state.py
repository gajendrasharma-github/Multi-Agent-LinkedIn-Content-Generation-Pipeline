import operator
from typing import TypedDict, Annotated


class PipelineState(TypedDict):

    theme: str

    topics: list
    selected: dict

    research_material: str
    research_insights: list
    sources: list

    post: str
    critique: dict

    attempt: int

    metrics: dict

    logs: Annotated[list, operator.add]

    final_post: str