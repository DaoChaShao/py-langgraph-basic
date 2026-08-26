#!/usr/bin/env python3.12
# -*- Coding: UTF-8 -*-
# @Time     :   2026/8/26 17:42
# @Author   :   Shawn
# @Version  :   Version 0.1.0
# @File     :   23_sqlite.py
# @Desc     :   

from datetime import datetime, timezone
from langchain_core.messages import HumanMessage, AIMessage, SystemMessage, ToolMessage
from langchain_core.runnables import RunnableConfig
from langchain_deepseek import ChatDeepSeek
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph import StateGraph, START, END, MessagesState
from langgraph.runtime import Runtime
from pathlib import Path
from pprint import pprint
from pydantic import BaseModel, SecretStr
from sqlite3 import connect
from typing import Literal, Union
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
    """ State class for storing messages and a name. """
    name: str


class Context(BaseModel):
    """ Context class for storing the DeepSeek model. """
    model: ChatDeepSeek


def ask_deepseek(state: State, runtime: Runtime[Context]) -> State:
    """ Ask the DeepSeek model a question """
    message = runtime.context.model.invoke(state["messages"])
    return State(name=state["name"], messages=[message])


def map_role(message: Union[HumanMessage, AIMessage, SystemMessage, ToolMessage]) -> str:
    """ Map a message object to its corresponding role. """
    if isinstance(message, HumanMessage):
        return "user"
    elif isinstance(message, AIMessage):
        return "assistant"
    elif isinstance(message, SystemMessage):
        return "system"
    elif isinstance(message, ToolMessage):
        return "tool"
    else:
        return "unknown"


def create_timestamp() -> str:
    """ Create a timestamp in ISO 8601 format. """
    return datetime.now(timezone.utc).isoformat()


def create_database(db_path: Union[str, Path]) -> None:
    """ Create a database table for storing messages. """
    with connect(db_path) as connection:
        connection.execute(
            "CREATE TABLE IF NOT EXISTS messages ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "role TEXT NOT NULL, "
            "content TEXT NOT NULL, "
            "thread_id TEXT NOT NULL, "
            "message_id TEXT NOT NULL, "
            "created_at TEXT NOT NULL"
            ")"
        )
        connection.commit()


def insert_message(
        db_path: Union[str, Path],
        *,
        role: str, content: str, thread_id: str, message_id: str, created_at: str
) -> None:
    """ Insert a message into the database. """
    with connect(db_path) as connection:
        connection.execute(
            """
            INSERT INTO messages (role,
                                  content,
                                  thread_id,
                                  message_id,
                                  created_at)

            VALUES (?, ?, ?, ?, ?)
            """,
            (role, content, thread_id, message_id, created_at)
        )
    connection.commit()


def query_database(db_path: Union[str, Path], *, query: str) -> None:
    """ Query the database and print the results. """
    with connect(db_path) as connection:
        cursor = connection.execute(query)
        for row in cursor:
            print(row)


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

    config: dict[str, str] = {"thread_id": "1"}
    former_state: State = State(name="Tom", messages=[HumanMessage(content=former_prompt)])
    former_result = graph.invoke(former_state, context=context, config=RunnableConfig(configurable=config))
    pprint(former_result, sort_dicts=False)

    later_state: State = State(name="Tom", messages=[HumanMessage(content=later_prompt)])
    later_result = graph.invoke(later_state, context=context, config=RunnableConfig(configurable=config))
    pprint(later_result, sort_dicts=False)

    db: Path = Path("data/db.sqlite3")
    # create_database(db)

    # for message in later_result["messages"]:
    #     # print(f"{map_role(message)}: {message.content}")
    #     # print(f"message_id: {message.id}")
    #     # print(f"thread_id: {config['thread_id']}")
    #     # print(f"created_at: {create_timestamp()}")
    #     insert_message(
    #         db,
    #         role=map_role(message),
    #         content=message.content,
    #         thread_id=config['thread_id'],
    #         message_id=message.id,
    #         created_at=create_timestamp()
    #     )

    query_database(db, query="SELECT * FROM messages")


if __name__ == "__main__":
    main()
