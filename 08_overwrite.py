#!/usr/bin/env python3.12
# -*- Coding: UTF-8 -*-
# @Time     :   2026/8/21 17:35
# @Author   :   Shawn
# @Version  :   Version 0.1.0
# @File     :   08_overwrite.py
# @Desc     :   

from langgraph.graph import StateGraph, START, END
from langgraph.types import Overwrite
from pydantic import BaseModel
from pprint import pprint
from typing import Annotated


def reducer(left: list[str], right: list[str]):
    """ Reduce the logs list """
    return left + right


def reduce_idx(curr: str, new: str):
    """ Reduce the logs list """
    if not curr: return new
    return curr + " -> " + new


class State(BaseModel):
    """ State """
    logs: Annotated[list[str], reducer]
    current: list[str]
    idx: Annotated[str, reduce_idx]


def upper_words(state: State) -> State:
    """ Upper the words in the logs list """
    current = [log.upper() for log in state.current]
    return State(logs=current, current=current, idx="upper_words")


def capitalise_words(state: State) -> dict:
    """ Capitalise the words in the logs list """
    current = [log.capitalize() for log in state.current]
    return {"logs": Overwrite(current), "current": current, "idx": "capitalise_words"}


def inverse_words(state: State) -> State:
    """ Inverse the words in the logs list """
    current = [log[::-1] for log in state.current]
    return State(logs=current, current=current, idx="inverse_words")


def main() -> None:
    """ Main Function """
    builder: StateGraph = StateGraph(State)

    builder.add_node("upper_words", upper_words)
    builder.add_node("capitalise_words", capitalise_words)
    builder.add_node("inverse_words", inverse_words)

    builder.add_edge(START, "upper_words")
    builder.add_edge("upper_words", "capitalise_words")
    builder.add_edge("capitalise_words", "inverse_words")
    builder.add_edge("inverse_words", END)

    graph = builder.compile()

    text: list[str] = ["hello"]
    idx: str = "Start"
    state: State = State(logs=text, current=text, idx=idx)
    result = graph.invoke(state)
    pprint(result, sort_dicts=False)


if __name__ == "__main__":
    main()
