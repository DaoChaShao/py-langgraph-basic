#!/usr/bin/env python3.12
# -*- Coding: UTF-8 -*-
# @Time     :   2026/8/24 15:02
# @Author   :   Shawn
# @Version  :   Version 0.1.0
# @File     :   16_dynamic_01_send.py
# @Desc     :   

from langgraph.graph import StateGraph, START, END
from langgraph.types import Send
from pydantic import BaseModel
from pprint import pprint
from typing import Annotated, TypedDict


def merge(left: list[list[str]], right: list[list[str]]) -> list[list[str]]:
    """ Merge parallel branch results. """
    return left + right


class State(BaseModel):
    """ Internal graph state. """
    current: Annotated[list[str], merge]


class Input(BaseModel):
    """ Graph input. """
    text: list[str]


class Output(BaseModel):
    """ Graph output. """
    results: Annotated[list[str], merge]


def process_words(state: dict) -> Output:
    print(f"Processing word: {state['word']}")
    return Output(results=[state["word"].upper()])


def router(state: Input):
    return [Send("process_words", {"word": word}) for word in state.text]


def main() -> None:
    """ Main function """
    builder = StateGraph(State, input_schema=Input, output_schema=Output)

    builder.add_node("process_words", process_words)
    # START
    builder.add_conditional_edges(START, router)
    # END
    builder.add_edge("process_words", END)

    graph = builder.compile()

    data = Input(text=["Tom", "Jerry"])
    result = graph.invoke(data)
    pprint(result, sort_dicts=False)


if __name__ == "__main__":
    main()
