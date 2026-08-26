#!/usr/bin/env python3.12
# -*- Coding: UTF-8 -*-
# @Time     :   2026/8/26 21:01
# @Author   :   Shawn
# @Version  :   Version 0.1.0
# @File     :   24_interrupt_02_option.py
# @Desc     :   

from langchain_core.runnables import RunnableConfig
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import StateGraph, START, END
from langgraph.types import Command, interrupt
from operator import add
from pprint import pprint
from pydantic import BaseModel
from random import choice
from typing import Optional, Annotated


class State(BaseModel):
    text: list[str]
    init_approval: bool
    is_approved: Optional[bool]
    paths: Annotated[list[str], add]


def upper_words(state: State) -> State:
    """ Upper the words. """
    current = [word.upper() for word in state.text]
    return State(
        text=current,
        init_approval=state.init_approval,
        is_approved=state.is_approved,
        paths=["upper_words"]
    )


def inverse_words(state: State) -> State:
    """ Inverse the words. """
    current = [word[::-1] for word in state.text]
    return State(
        text=current,
        init_approval=state.init_approval,
        is_approved=state.is_approved,
        paths=["inverse_words"]
    )


def simulate_init_approval(options: Optional[list[bool]] = None) -> bool:
    """ Simulate approval. """
    if options is None:
        options = [True, False]
    return choice(options)


def simulate_select_approval(options: Optional[list[str]] = None) -> tuple[str, bool]:
    """ Simulate selection approval. """
    mapper: dict = {
        "yes": True,
        "no": False,
    }
    if options is None:
        options = ["yes", "no"]
    label = choice(options)
    return label, mapper[label]


def router(state: State) -> Command:
    is_approved: str = interrupt({
        "question": "Should we call the Upper Words function?",
        "options": [
            {"label": "Yes", "value": True},
            {"label": "No", "value": False},
        ]
    })
    match is_approved:
        case True:
            return Command(
                goto="upper_words",
                update={
                    "text": state.text,
                    "init_approval": state.init_approval,
                    "is_approved": is_approved,
                    "paths": state.paths + ["router"]
                }
            )
        case _:
            return Command(
                goto="inverse_words",
                update={
                    "text": state.text,
                    "init_approval": state.init_approval,
                    "is_approved": is_approved,
                    "paths": state.paths + ["router"]
                }
            )


def main() -> None:
    """ Main Function """
    builder = StateGraph(State)

    builder.add_node("upper_words", upper_words)
    builder.add_node("inverse_words", inverse_words)
    builder.add_node("router", router)

    builder.add_edge(START, "router")
    builder.add_edge("upper_words", END)
    builder.add_edge("inverse_words", END)

    checkpointer: InMemorySaver = InMemorySaver()
    graph = builder.compile(checkpointer=checkpointer)

    config: dict[str, str] = {"thread_id": "1"}
    init_approval: bool = simulate_init_approval()
    print(f"Initial Approval: {init_approval}")
    state: State = State(text=["hello"], init_approval=init_approval, is_approved=None, paths=[])
    result = graph.invoke(state, config=RunnableConfig(configurable=config))
    pprint(result, sort_dicts=False)

    label, value = simulate_select_approval()
    print(f"Selected Approval: {label}: {value}")
    result = graph.invoke(Command(resume=value), config=RunnableConfig(configurable=config))
    pprint(result, sort_dicts=False)


if __name__ == "__main__":
    main()
