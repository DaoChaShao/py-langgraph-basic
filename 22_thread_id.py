#!/usr/bin/env python3.12
# -*- Coding: UTF-8 -*-
# @Time     :   2026/8/26 16:43
# @Author   :   Shawn
# @Version  :   Version 0.1.0
# @File     :   22_thread_id.py
# @Desc     :   

from langchain_core.messages import HumanMessage
from langchain_core.runnables import RunnableConfig
from langchain_deepseek import ChatDeepSeek
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.runtime import Runtime
from pathlib import Path
from pprint import pprint
from pydantic import BaseModel, SecretStr
from typing import Literal
from yaml import safe_load, dump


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
    """
    Initialise a DeepSeek model for use in the application.
    :param api_key: API key for authentication
    :param deepseek_model: DeepSeek model name
    :param base_url: Base URL for the DeepSeek API
    :param thinking_mode: Thinking mode for the model
    :return: initialised DeepSeek model
    """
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


class State(MessagesState):
    name: str


class Context(BaseModel):
    model: ChatDeepSeek


def ask_deepseek(state: State, runtime: Runtime[Context]) -> State:
    """ Ask the DeepSeek model a question """
    message = runtime.context.model.invoke(state["messages"])
    return State(name=state["name"], messages=[message])


def main() -> None:
    """ Main Function """
    builder = StateGraph(State, Context)

    builder.add_node("ask_deepseek", ask_deepseek)
    builder.add_edge(START, "ask_deepseek")
    builder.add_edge("ask_deepseek", END)

    checkpoint: InMemorySaver = InMemorySaver()
    graph = builder.compile(checkpointer=checkpoint)

    API_KEY: str = load_yaml("configs.yaml", display=False)["api_key"]
    former_prompt: str = "Hello, my name is Tom."
    later_prompt: str = "Hi, who am I?"
    context: Context = Context(model=init_deepseek_model(API_KEY))

    former_state: State = State(name="Tom", messages=[HumanMessage(content=former_prompt)])
    former_result = graph.invoke(former_state, context=context, config=RunnableConfig(configurable={"thread_id": "1"}))
    pprint(former_result, sort_dicts=False)

    later_state: State = State(name="Tom", messages=[HumanMessage(content=later_prompt)])
    later_result = graph.invoke(later_state, context=context, config=RunnableConfig(configurable={"thread_id": "1"}))
    pprint(later_result, sort_dicts=False)

    base_state: State = State(name="Tom", messages=[HumanMessage(content=later_prompt)])
    base_result = graph.invoke(base_state, context=context, config=RunnableConfig(configurable={"thread_id": "2"}))
    pprint(base_result, sort_dicts=False)


if __name__ == "__main__":
    main()
