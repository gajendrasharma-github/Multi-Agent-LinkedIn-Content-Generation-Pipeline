from pipeline import build_graph
from utils.logger import get_logger

logger = get_logger("main")


def run_pipeline(theme):

    logger.info(f"Starting pipeline | theme='{theme}'")

    graph = build_graph()

    state = {
        "theme": theme,
        "attempt": 0
    }

    final_state = None

    for step in graph.stream(state):

        node_name = list(step.keys())[0]

        logger.info(f"Node executed: {node_name}")

        final_state = step[node_name]

    logger.info("Pipeline execution completed")

    return final_state


if __name__ == "__main__":

    theme = "AI Agents vs LLM"

    result = run_pipeline(theme)

    print("\nFinal Post:\n")
    print(result.get("final_post", "No approved post generated"))