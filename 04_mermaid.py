#!/usr/bin/env python3.12
# -*- Coding: UTF-8 -*-
# @Time     :   2026/8/21 16:33
# @Author   :   Shawn
# @Version  :   Version 0.1.0
# @File     :   04_mermaid.py
# @Desc     :   

from langgraph.graph import StateGraph, START, END
from operator import add
from pprint import pprint
from typing import TypedDict, Annotated


class State(TypedDict):
    logs: Annotated[list[str], add]
    current: list[str]
    idx: str


def upper_words(state: State) -> State:
    """ Upper the words in the logs list """
    current = [log.upper() for log in state["current"]]
    return {
        "logs": current,
        "current": current,
        "idx": state["idx"] + " -> upper_words",
    }


def inverse_words(state: State) -> State:
    """ Inverse the words in the logs list """
    current = [log[::-1] for log in state["current"]]
    return {
        "logs": current,
        "current": current,
        "idx": state["idx"] + " -> inverse_words",
    }


def main() -> None:
    """ Main Function """
    builder: StateGraph = StateGraph(State)

    builder.add_node("upper_words", upper_words)
    builder.add_node("inverse_words", inverse_words)

    builder.add_edge(START, "upper_words")
    builder.add_edge("upper_words", "inverse_words")
    builder.add_edge("inverse_words", END)

    graph = builder.compile()

    text: list[str] = ["hello"]
    idx: str = "Start"
    state: State = State(logs=text, current=text, idx=str(idx))
    result = graph.invoke(state)
    pprint(result, sort_dicts=False)

    graph.get_graph().draw_mermaid_png(output_file_path="data/graph.png")
    print(graph.get_graph().draw_mermaid())


if __name__ == "__main__":
    main()
