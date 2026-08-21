#!/usr/bin/env python3.12
# -*- Coding: UTF-8 -*-
# @Time     :   2026/8/21 15:12
# @Author   :   Shawn
# @Version  :   Version 0.1.0
# @File     :   01_state.py
# @Desc     :   

from operator import add
from typing import TypedDict, Annotated


class State(TypedDict):
    logs: Annotated[list[str], add]
    id: str


def main() -> None:
    """ Main Function """
    state = State(logs=[], id="01")
    print(state)


if __name__ == "__main__":
    main()
