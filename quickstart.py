"""Minimal CLI to train/load VecBot and query a single prompt."""

import argparse
from pathlib import Path

from simple_vector_chatbot import Chatbot
from simple_vector_chatbot.classifier import IntentClassifier
from simple_vector_chatbot.middleware import Gateway
from simple_vector_chatbot.tool import ResponseTool, UnknownTool
from simple_vector_chatbot.trainer.trainer import VecTrainer

DEFAULT_CORPUS = "app/data/corpus"
DEFAULT_PERSIST_DIR = "vec_chrom_db"


def ensure_vector_store(corpus_path: str, persist_dir: str, skip_train: bool) -> bool:
    """Train the vector store unless we already have one and skip_train is set."""
    corpus_dir = Path(corpus_path)
    if not corpus_dir.exists():
        raise FileNotFoundError(f"Corpus directory not found: {corpus_dir}")

    persist_path = Path(persist_dir)
    if skip_train and persist_path.exists():
        return False

    VecTrainer(corpus_path=str(corpus_dir)).train()
    return True


def build_chatbot(corpus_path: str, default_response: str) -> Chatbot:
    """Wire up a Chatbot with a response tool backed by the vector store."""
    response_tool = ResponseTool(corpus_path=corpus_path)
    unknown_tool = UnknownTool(default_response=default_response)
    classifier = IntentClassifier(
        tools=[response_tool],
        default_response=default_response,
        response_tool=response_tool,
        unknown_tool=unknown_tool,
    )
    gateway = Gateway(
        tools=[response_tool],
        classifier=classifier,
        default_response=default_response,
    )
    return Chatbot(
        tools=[response_tool],
        default_response=default_response,
        gateway_adapter=gateway,
    )


def main():
    parser = argparse.ArgumentParser(description="VecBot quickstart runner")
    parser.add_argument(
        "--corpus",
        default=DEFAULT_CORPUS,
        help="Path to YAML corpus directory (default: app/data/corpus).",
    )
    parser.add_argument(
        "--prompt",
        default="Hello! How can you help me?",
        help="User prompt to send to VecBot.",
    )
    parser.add_argument(
        "--skip-train",
        action="store_true",
        help="Use an existing vector store if present instead of rebuilding.",
    )
    args = parser.parse_args()

    trained = ensure_vector_store(
        corpus_path=args.corpus, persist_dir=DEFAULT_PERSIST_DIR, skip_train=args.skip_train
    )
    if trained:
        print(f"Vector store built at: {DEFAULT_PERSIST_DIR}")
    elif args.skip_train:
        print(f"Using existing vector store at: {DEFAULT_PERSIST_DIR}")

    bot = build_chatbot(
        corpus_path=args.corpus,
        default_response="Sorry, I don't have an answer yet.",
    )

    response = bot.get_response(args.prompt)
    print(f"> {args.prompt}")
    print(f"< {response.text}")
    if response.extra_data:
        print(f"(extra data: {response.extra_data})")
    if response.confidence is not None:
        print(f"(confidence: {response.confidence})")


if __name__ == "__main__":
    main()
