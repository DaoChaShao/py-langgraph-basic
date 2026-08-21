#!/usr/bin/env python3.12
# -*- Coding: UTF-8 -*-
# @Time     :   2026/8/21 21:36
# @Author   :   Shawn
# @Version  :   Version 0.1.0
# @File     :   13_branch.py
# @Desc     :   

from langgraph.graph import StateGraph, START, END
from pydantic import BaseModel
from pprint import pprint
from typing import Annotated


def merge(left: list[list[str]], right: list[list[str]]) -> list[list[str]]:
    """ Merge parallel branch results. """
    return left + right


class State(BaseModel):
    """ Internal graph state. """
    path: list[str]
    current: list[str]


class Input(BaseModel):
    """ Graph input. """
    site: str
    text: list[str]


class Output(BaseModel):
    """ Graph output. """
    sites: Annotated[list[list[str]], merge]
    results: Annotated[list[list[str]], merge]


def upper_words(state: Input) -> State:
    """ Upper the words. """
    current = [word.upper() for word in state.text]
    return State(path=[state.site, "upper_words", ], current=current)


def capitalise_words(state: State) -> Output:
    """ Capitalise the words. """
    current = [word.capitalize() for word in state.current]
    return Output(sites=[state.path + ["capitalise_words"]], results=[current])


def inverse_words(state: State) -> Output:
    """ Inverse the words. """
    current = [word[::-1] for word in state.current]
    return Output(sites=[state.path + ["inverse_words"]], results=[current])


def main() -> None:
    """ Main function """
    builder = StateGraph(State, input_schema=Input, output_schema=Output)

    builder.add_node("upper_words", upper_words, )
    builder.add_node("capitalise_words", capitalise_words, )
    builder.add_node("inverse_words", inverse_words, )

    # START
    builder.add_edge(START, "upper_words")

    # Branch
    builder.add_edge("upper_words", "capitalise_words")
    builder.add_edge("upper_words", "inverse_words")

    # END
    builder.add_edge("capitalise_words", END)
    builder.add_edge("inverse_words", END)

    graph = builder.compile()

    data = Input(site="Start", text=["hello"])
    result = graph.invoke(data)
    pprint(result, sort_dicts=False)


if __name__ == "__main__":
    main()
