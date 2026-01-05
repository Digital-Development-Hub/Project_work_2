# app/models.py

from typing import Type
from pydantic import BaseModel
from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os

from .schemas import Customer, Product, DataType

# Load environment variables once
load_dotenv()


def get_llm(model_name: str = "meta-llama/llama-4-scout-17b-16e-instruct", temperature: float = 0.0) -> ChatGroq:
    """
    Returns a configured ChatGroq LLM client.
    Assumes GROQ_API_KEY is set in environment or .env file.
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not set in environment/.env")

    return ChatGroq(
        model=model_name,
        temperature=temperature,
        api_key=api_key,
    )


def get_schema_for_type(data_type: DataType) -> Type[BaseModel]:
    """
    Maps logical data_type to a Pydantic schema.
    Extend this when you add more data types.
    """
    if data_type == DataType.CUSTOMER:
        return Customer
    elif data_type == DataType.PRODUCT:
        return Product
    else:
        # Default to Customer if unknown, or raise an error
        raise ValueError(f"Unsupported data_type: {data_type}")
