#!/usr/bin/env python3.12
# -*- Coding: UTF-8 -*-
# @Time     :   2026/8/21 21:22
# @Author   :   Shawn
# @Version  :   Version 0.1.0
# @File     :   12_node_sequence.py
# @Desc     :   

from ast import literal_eval
from langchain_core.prompts import ChatPromptTemplate
from langchain_deepseek import ChatDeepSeek
from langgraph.graph import StateGraph, START, END
from langgraph.runtime import Runtime
from pathlib import Path
from pydantic import BaseModel, SecretStr
from pprint import pprint
from typing import Annotated, Literal, Sequence
from yaml import safe_load, dump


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
    model: ChatDeepSeek
    prompt: ChatPromptTemplate


class Input(BaseModel):
    """ Input State """
    idx: str
    text: list[str]


class Output(BaseModel):
    """ Output State """
    idx: str
    result: list[str]


def upper_words(state: Input) -> State:
    """ Upper the words in the logs list """
    current = [log.upper() for log in state.text]
    return State(idx="upper_words", current=current, logs=current)


def capitalise_words(state: State) -> State:
    """ Capitalise the words in the logs list """
    current = [log.capitalize() for log in state.current]
    return State(idx="capitalise_words", current=current, logs=current)


def sort_words(state: State, runtime: Runtime[Context]) -> State:
    """ Sort the words in the logs list """
    response = runtime.context.model.invoke(runtime.context.prompt.invoke({"words": state.current}))
    current: list[str] = literal_eval(response.content)
    return State(idx="sort_words", current=current, logs=current)


def inverse_words(state: State) -> Output:
    """ Inverse the words in the logs list """
    current = [log[::-1] for log in state.current]
    return Output(idx="inverse_words", result=current)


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


def main() -> None:
    """ Main Function """
    builder: StateGraph = StateGraph(State, Context, input_schema=Input, output_schema=Output)

    builder.add_sequence([
        ("upper_words", upper_words),
        ("capitalise_words", capitalise_words),
        ("sort_words", sort_words),
        ("inverse_words", inverse_words),
    ])

    builder.add_edge(START, "upper_words")
    # The END edge can be ignored as it is added automatically
    # builder.add_edge("inverse_words", END)

    graph = builder.compile()

    data: Input = Input(idx="Start", text=["hello"])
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
