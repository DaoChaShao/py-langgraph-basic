#!/usr/bin/env python3.12
# -*- Coding: UTF-8 -*-
# @Time     :   2026/8/21 15:20
# @Author   :   Shawn
# @Version  :   Version 0.1.0
# @File     :   02_nodes.py
# @Desc     :   

from operator import add
from typing import TypedDict, Annotated


class State(TypedDict):
    logs: Annotated[list[str], add]
    id: str


def upper_words(state: State) -> State:
    """ Upper the words in the logs list """
    state["logs"] = [log.upper() for log in state["logs"]]
    return state


def inverse_words(state: State) -> State:
    """ Inverse the words in the logs list """
    state["logs"] = [log[::-1] for log in state["logs"]]
    return state


def main() -> None:
    """ Main Function """
    state = State(logs=["hello", "world"], id="01")
    print(state)

    state = upper_words(state)
    print(state)

    state = inverse_words(state)
    print(state)


if __name__ == "__main__":
    main()
