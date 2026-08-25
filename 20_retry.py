#!/usr/bin/env python3.12
# -*- Coding: UTF-8 -*-
# @Time     :   2026/8/25 21:53
# @Author   :   Shawn
# @Version  :   Version 0.1.0
# @File     :   20_retry.py
# @Desc     :   

from langgraph.graph import StateGraph, START, END
from langgraph.types import RetryPolicy
from pprint import pprint
from pydantic import BaseModel
from requests import HTTPError
from random import uniform


class State(BaseModel):
    attempts: int
    status: str | None


def simulate_error(state: State) -> State:
    curr_attempts: int = state.attempts + 1
    print("Try connecting...")
    if uniform(0, 1) < 0.7:
        raise HTTPError(f"This is {curr_attempts} attempt simulated error.")
    else:
        print(f"Success on the {curr_attempts} attempt.")
        return State(attempts=curr_attempts, status="Success")


def main() -> None:
    """ Main Function """
    builder: StateGraph = StateGraph(State)

    builder.add_node(
        "simulate_error", simulate_error,
        retry_policy=RetryPolicy(
            max_attempts=3,
            initial_interval=0.5,  # First attempt interval in seconds
            backoff_factor=2.0,  # Exponential backoff factor
            max_interval=128.0,  # Maximum interval between two attempts in seconds
            jitter=True,  # Add random jitter to the interval to avoid synchronisation
            retry_on=(HTTPError,)
        ),
    )

    builder.add_edge(START, "simulate_error")
    builder.add_edge("simulate_error", END)

    graph = builder.compile()

    state: State = State(attempts=0, status=None)
    result = graph.invoke(state)
    pprint(result, sort_dicts=False)


if __name__ == "__main__":
    main()
