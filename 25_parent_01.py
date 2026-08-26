#!/usr/bin/env python3.12
# -*- Coding: UTF-8 -*-
# @Time     :   2026/8/26 22:12
# @Author   :   Shawn
# @Version  :   Version 0.1.0
# @File     :   25_parent_01.py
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


def call_child_graph(child_graph, child_state):
    """ Call child. """
    return child_graph.invoke(child_state)


def main() -> None:
    """ Main Function """
    child_builder: StateGraph = StateGraph(ChildState)
    child_builder.add_node("upper_words", upper_words)
    child_builder.add_edge(START, "upper_words")
    child_builder.add_edge("upper_words", END)
    child_graph = child_builder.compile()
    child_state: ChildState = ChildState(text=["hello"], paths=["Start"])

    parent_builder: StateGraph = StateGraph(ParentState)
    parent_builder.add_node("inverse_words", inverse_words)
    parent_builder.add_edge(START, "inverse_words")
    parent_builder.add_edge("inverse_words", END)
    parent_graph = parent_builder.compile()

    entries = call_child_graph(child_graph, child_state)
    parent_state: ParentState = ParentState(text=entries["text"], paths=entries["paths"])
    result = parent_graph.invoke(parent_state)
    pprint(result, sort_dicts=False)
    parent_graph.get_graph().draw_mermaid_png(output_file_path="data/graph.png")


if __name__ == "__main__":
    main()
