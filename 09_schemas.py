#!/usr/bin/env python3.12
# -*- Coding: UTF-8 -*-
# @Time     :   2026/8/21 18:08
# @Author   :   Shawn
# @Version  :   Version 0.1.0
# @File     :   09_schemas.py
# @Desc     :   

from langgraph.graph import StateGraph, START, END
from langgraph.runtime import Runtime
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
    """ Dynamic Overall State """
    idx: Annotated[str, reduce_idx]
    current: list[str]
    logs: Annotated[list[str], reducer]


class Context(BaseModel):
    """ Context State """
    idx: str


class Input(BaseModel):
    """ Input State """
    text: list[str]


class Output(BaseModel):
    """ Output State """
    idx: str
    result: list[str]


def upper_words(state: Input, runtime: Runtime[Context]) -> State:
    """ Upper the words in the logs list """
    current = [log.upper() for log in state.text]
    return State(idx=runtime.context.idx + " -> " + "upper_words", current=current, logs=current)


def capitalise_words(state: State) -> State:
    """ Capitalise the words in the logs list """
    current = [log.capitalize() for log in state.current]
    return State(idx="capitalise_words", current=current, logs=current)


def inverse_words(state: State) -> Output:
    """ Inverse the words in the logs list """
    current = [log[::-1] for log in state.current]
    return Output(idx="inverse_words", result=current)


def main() -> None:
    """ Main Function """
    builder: StateGraph = StateGraph(State, Context, input_schema=Input, output_schema=Output)

    builder.add_node("upper_words", upper_words)
    builder.add_node("capitalise_words", capitalise_words)
    builder.add_node("inverse_words", inverse_words)

    builder.add_edge(START, "upper_words")
    builder.add_edge("upper_words", "capitalise_words")
    builder.add_edge("capitalise_words", "inverse_words")
    builder.add_edge("inverse_words", END)

    graph = builder.compile()

    data: Input = Input(text=["hello"])
    context: Context = Context(idx="Start")

    result = graph.invoke(data, context=context)
    pprint(result, sort_dicts=False)


if __name__ == "__main__":
    main()
