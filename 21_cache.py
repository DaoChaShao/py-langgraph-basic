#!/usr/bin/env python3.12
# -*- Coding: UTF-8 -*-
# @Time     :   2026/8/26 15:41
# @Author   :   Shawn
# @Version  :   Version 0.1.0
# @File     :   21_cache.py
# @Desc     :   

from langgraph.cache.memory import InMemoryCache
from langgraph.graph import StateGraph, START, END
from langgraph.types import CachePolicy
from pydantic import BaseModel
from random import randint
from time import sleep


class State(BaseModel):
    invokes: int


def simulate_ask_deepseek(state: State) -> State:
    print("Call ask_deepseek EXECUTED")
    return State(invokes=state.invokes + 1)


def simulate_connection_interval(left: int = 2, right: int = 3) -> int:
    return randint(left, right)


def main() -> None:
    """ Main Function """
    builder = StateGraph(State)

    builder.add_node(
        "ask_deepseek", simulate_ask_deepseek,
        cache_policy=CachePolicy(ttl=3, )
    )

    builder.add_edge(START, "ask_deepseek")
    builder.add_edge("ask_deepseek", END)

    graph = builder.compile(cache=InMemoryCache())

    state: State = State(invokes=0)
    graph.invoke(state)

    interval: int = simulate_connection_interval()
    print(f"Sleeping for {interval} seconds.")
    sleep(interval)

    graph.invoke(state)


if __name__ == "__main__":
    main()
