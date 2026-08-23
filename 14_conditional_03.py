#!/usr/bin/env python3.12
# -*- Coding: UTF-8 -*-
# @Time     :   2026/8/23 22:34
# @Author   :   Shawn
# @Version  :   Version 0.1.0
# @File     :   14_conditional_03.py
# @Desc     :   

from ast import literal_eval
from pathlib import Path
from langchain_core.prompts import ChatPromptTemplate
from langchain_deepseek import ChatDeepSeek
from langgraph.graph import StateGraph, START, END
from langgraph.runtime import Runtime
from random import randint
from pydantic import BaseModel, SecretStr
from pprint import pprint
from typing import Annotated, Literal
from yaml import safe_load, dump


def merge(left: list[list[str]], right: list[list[str]]) -> list[list[str]]:
    """ Merge parallel branch results. """
    return left + right


def randomness() -> int:
    """ Randomness """
    return randint(0, 1)


class State(BaseModel):
    """ Internal graph state. """
    path: list[str]
    current: list[str]
    direction: int


class Context(BaseModel):
    """ Context State """
    model: ChatDeepSeek
    prompt: ChatPromptTemplate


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
    return State(path=[state.site, "upper_words"], current=current, direction=randomness())


def capitalise_words(state: State) -> Output:
    """ Capitalise the words. """
    current = [word.capitalize() for word in state.current]
    return Output(sites=[state.path + ["capitalise_words"]], results=[current])


def inverse_words(state: State) -> Output:
    """ Inverse the words. """
    current = [word[::-1] for word in state.current]
    return Output(sites=[state.path + ["inverse_words"]], results=[current])


def sort_words(state: State, runtime: Runtime[Context]) -> Output:
    """ Sort the words in the logs list """
    response = runtime.context.model.invoke(runtime.context.prompt.invoke({"words": state.current}))
    current: list[str] = literal_eval(response.content)
    return Output(sites=[state.path + ["sort_words"]], results=[current])


def init_deepseek_model(
        api_key: str,
        *,
        deepseek_model: str | Literal["deepseek-v4-flash", "deepseek-v4-pro"] = "deepseek-v4-flash",
        base_url: str | Literal[
            "https://api.deepseek.com",
            "https://api.deepseek.com/anthropic"
        ] = "https://api.deepseek.com",
        thinking_mode: str | Literal["enabled", "disabled"] = "disabled"
) -> ChatDeepSeek:
    """ Initialise the DeepSeek model """
    return ChatDeepSeek(
        api_key=SecretStr(api_key),
        model=deepseek_model,
        base_url=base_url,
        extra_body={"thinking": {"type": thinking_mode}}
    )


def load_yaml(filepath: str | Path, *, display: bool = True) -> dict:
    """
    Load and parse a YAML configuration file safely.
    :param filepath: Path to the YAML file
    :param display: Whether to display the loading result
    :return: Dictionary containing YAML data
    """
    path = Path(filepath) if isinstance(filepath, str) else filepath
    if not path.exists():
        raise FileNotFoundError(f"YAML config file not found at: {path}")

    with open(path, "r", encoding="utf-8") as file:
        data = safe_load(file)
    if display:
        print(f"Loaded YAML config from: {path.resolve()}")
        print(dump(data, allow_unicode=True, sort_keys=False).strip())
    return data


def route(state: State) -> list[str] | str:
    direction: int = state.direction
    match direction:
        case 0:
            print("Taking the capitalise_words path")
            return ["capitalise", "sort"]
        case 1:
            print("Taking the inverse_words path")
            return "inverse"
        case _:
            raise ValueError(f"Invalid direction: {direction}")


def main() -> None:
    """ Main function """
    builder = StateGraph(State, input_schema=Input, output_schema=Output)

    builder.add_node("upper_words", upper_words)
    builder.add_node("capitalise_words", capitalise_words)
    builder.add_node("sort_words", sort_words)
    builder.add_node("inverse_words", inverse_words)

    # START
    builder.add_edge(START, "upper_words")

    # Branch
    builder.add_conditional_edges(
        "upper_words",
        route, path_map={
            "capitalise": "capitalise_words",
            "sort": "sort_words",
            "inverse": "inverse_words"
        }
    )

    # END
    builder.add_edge("capitalise_words", END)
    builder.add_edge("inverse_words", END)
    builder.add_edge("sort_words", END)

    graph = builder.compile()

    data = Input(site="Start", text=["hello"])
    API_KEY: str = load_yaml("configs.yaml", display=False)["api_key"]
    PROMPT: ChatPromptTemplate = ChatPromptTemplate.from_template(
        """
        Sort the letters of each word in the list alphabetically.
        Keep all letters exactly as they are, including their case.
        Do not add or remove any letters.
        Input:
        {words}
        Return only the resulting Python list.
        Do not add any explanation.
        """
    )
    context: Context = Context(model=init_deepseek_model(API_KEY), prompt=PROMPT)

    result = graph.invoke(data, context=context)
    pprint(result, sort_dicts=False)


if __name__ == "__main__":
    main()
