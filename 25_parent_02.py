#!/usr/bin/env python3.12
# -*- Coding: UTF-8 -*-
# @Time     :   2026/8/26 22:29
# @Author   :   Shawn
# @Version  :   Version 0.1.0
# @File     :   25_parent_02.py
# @Desc     :   

from langgraph.graph import StateGraph, START, END
from operator import add
from pprint import pprint
from pydantic import BaseModel
from typing import Annotated


class ChildState(BaseModel):
    text: list[str]
    paths: Annotated[list[str], add]


def upper_words(state: ChildState) -> ChildState:
    """ Upper the words. """
    current = [word.upper() for word in state.text]
    return ChildState(text=current, paths=["upper_words"])


class ParentState(BaseModel):
    text: list[str]
    paths: Annotated[list[str], add]


def inverse_words(state: ParentState) -> ParentState:
    """ Inverse the words. """
    current = [word[::-1] for word in state.text]
    return ParentState(text=current, paths=["inverse_words"])


def display_graph(graph, indent=0) -> None:
    """ Show graph. """
    prefix = " " * indent
    print(f"{prefix}Graph")
    for name in graph.nodes:
        print(f"{prefix}├── {name}")
    for name, subgraph in graph.get_subgraphs():
        print(f"{prefix}└── Subgraph: {name}")
        display_graph(subgraph, indent + 4)


def main() -> None:
    """ Main Function """
    child_builder: StateGraph = StateGraph(ChildState)
    child_builder.add_node("upper_words", upper_words)
    child_builder.add_edge(START, "upper_words")
    child_builder.add_edge("upper_words", END)
    child_graph = child_builder.compile()

    parent_builder: StateGraph = StateGraph(ParentState)
    parent_builder.add_node("inverse_words", inverse_words)
    parent_builder.add_node("child", child_graph)
    parent_builder.add_edge(START, "child")
    parent_builder.add_edge("child", "inverse_words")
    parent_builder.add_edge("inverse_words", END)
    parent_graph = parent_builder.compile()

    parent_state: ParentState = ParentState(text=["hello"], paths=[])
    result = parent_graph.invoke(parent_state)
    pprint(result, sort_dicts=False)
    parent_graph.get_graph().draw_mermaid_png(output_file_path="data/graph.png")

    display_graph(parent_graph)


if __name__ == "__main__":
    main()
