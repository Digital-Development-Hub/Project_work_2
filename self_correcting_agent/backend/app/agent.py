# from typing import TypedDict, Annotated, Sequence
# from langgraph.graph import StateGraph, END
# from langgraph.graph.message import add_messages
# from pydantic import ValidationError
# from langchain_groq import ChatGroq
# from langchain_core.messages import BaseMessage, HumanMessage, AIMessage
# import operator
# from .schemas import Customer, ValidationError, AgentIteration
# from .models import get_model

# class AgentState(TypedDict):
#     input_data: str
#     parsed_json: dict
#     validation_errors: list[ValidationError]
#     iteration: int
#     max_iterations: int
#     data_type: str
#     messages: Annotated[Sequence[BaseMessage], add_messages]

# def parse_node(state: AgentState) -> AgentState:
#     """Node 1: Parse raw data to JSON using LLM"""
#     llm = ChatGroq(model="llama3-8b-8192", temperature=0)
    
#     prompt = f"""
#     Convert this messy data to clean {state['data_type']} JSON:
#     {state['input_data']}
    
#     Schema: {Customer.model_json_schema()}
#     Return ONLY valid JSON, no explanations.
#     """
    
#     response = llm.invoke([HumanMessage(content=prompt)])
#     state["parsed_json"] = eval(response.content)  # Simple eval for demo
#     state["messages"] = state["messages"] + [AIMessage(content=f"Parsed: {response.content}")]
#     return state

# def validate_node(state: AgentState) -> str:
#     """Node 2: Validate JSON against Pydantic schema"""
#     try:
#         if state["data_type"] == "customer":
#             Customer(**state["parsed_json"])
#         state["validation_errors"] = []
#         return "success"
#     except ValidationError as e:
#         state["validation_errors"] = [
#             ValidationError(field=err["loc"][0], message=err["msg"], value=err["input"])
#             for err in e.errors()
#         ]
#         return "reflect"

# def reflect_node(state: AgentState) -> AgentState:
#     """Node 3: Reflect on errors and generate fix instructions"""
#     state["iteration"] += 1
    
#     if state["iteration"] >= state["max_iterations"]:
#         return END
    
#     llm = ChatGroq(model="llama3-8b-8192", temperature=0)
    
#     errors_str = "\n".join([f"- {err.field}: {err.message}" for err in state["validation_errors"]])
#     prompt = f"""
#     Current JSON has errors:
#     {errors_str}
    
#     Current data: {state['parsed_json']}
    
#     Fix these errors and return corrected JSON matching schema:
#     {Customer.model_json_schema()}
    
#     Return ONLY valid JSON.
#     """
    
#     response = llm.invoke([HumanMessage(content=prompt)])
#     state["parsed_json"] = eval(response.content)
#     state["messages"] = state["messages"] + [AIMessage(content=f"Fixed iteration {state['iteration']}: {response.content}")]
#     return state

# --------------------------------------------------
# app/agent.py (only snippets showing changes)

# from typing import TypedDict, Annotated, Sequence
# from langgraph.graph import StateGraph, END
# from langgraph.graph.message import add_messages
# from langchain_core.messages import BaseMessage, HumanMessage, AIMessage

# from .schemas import Customer, DataType, ValidationError
# from .models import get_llm, get_schema_for_type
# from .utils import safe_parse_json, format_validation_errors


# class AgentState(TypedDict):
#     input_data: str
#     parsed_json: dict
#     validation_errors: list[ValidationError]
#     iteration: int
#     max_iterations: int
#     data_type: DataType
#     messages: Annotated[Sequence[BaseMessage], add_messages]


# def parse_node(state: AgentState) -> AgentState:
#     """Node 1: Parse raw data to JSON using LLM"""
#     llm = get_llm()
#     schema_cls = get_schema_for_type(state["data_type"])

#     prompt = f"""
#     Convert this messy data to clean JSON matching this schema:

#     {schema_cls.model_json_schema()}

#     Data:
#     {state['input_data']}

#     Requirements:
#     - Return ONLY the JSON object.
#     - Do not include explanations or comments.
#     """

#     response = llm.invoke([HumanMessage(content=prompt)])
#     parsed = safe_parse_json(response.content)
#     state["parsed_json"] = parsed
#     state["messages"] = list(state["messages"]) + [
#         AIMessage(content=f"Parsed candidate: {response.content}")
#     ]
#     return state


# def validate_node(state: AgentState) -> str:
#     """Node 2: Validate JSON against Pydantic schema"""
#     schema_cls = get_schema_for_type(state["data_type"])
#     try:
#         schema_cls(**state["parsed_json"])
#         state["validation_errors"] = []
#         return "success"
#     except Exception as e:
#         # Convert Pydantic ValidationError to our own ValidationError list
#         try:
#             from pydantic import ValidationError as PydanticError

#             if isinstance(e, PydanticError):
#                 verrors = []
#                 for err in e.errors():
#                     verrors.append(
#                         ValidationError(
#                             field=str(err["loc"][0]),
#                             message=err["msg"],
#                             value=err["input"],
#                         )
#                     )
#                 state["validation_errors"] = verrors
#                 return "reflect"
#         except Exception:
#             # Fallback: one generic error
#             state["validation_errors"] = [
#                 ValidationError(field="__all__", message=str(e), value=None)
#             ]
#             return "reflect"


# def reflect_node(state: AgentState) -> AgentState:
#     """Node 3: Reflect on errors and generate fixed JSON"""
#     state["iteration"] += 1
#     if state["iteration"] >= state["max_iterations"]:
#         return state  # Will terminate after this in the graph

#     llm = get_llm()
#     schema_cls = get_schema_for_type(state["data_type"])
#     errors_str = format_validation_errors(state["validation_errors"])

#     prompt = f"""
#     You are a data cleaning assistant.

#     The current JSON does NOT satisfy this schema:
#     {schema_cls.model_json_schema()}

#     Current JSON:
#     {state['parsed_json']}

#     Validation errors:
#     {errors_str}

#     Fix the JSON so that it satisfies the schema.
#     - Keep the user's intent.
#     - Convert types and formats as needed.
#     - Return ONLY the corrected JSON object.
#     """

#     response = llm.invoke([HumanMessage(content=prompt)])
#     fixed = safe_parse_json(response.content)
#     state["parsed_json"] = fixed
#     state["messages"] = list(state["messages"]) + [
#         AIMessage(content=f"Fixed at iteration {state['iteration']}: {response.content}")
#     ]
#     return state


# # Build the graph
# def create_validation_workflow(data_type: str, max_iterations: int = 5):
#     workflow = StateGraph(AgentState)
    
#     # Add nodes
#     workflow.add_node("parse", parse_node)
#     workflow.add_node("validate", validate_node)
#     workflow.add_node("reflect", reflect_node)
    
#     # Add edges
#     workflow.set_entry_point("parse")
#     workflow.add_edge("parse", "validate")
#     workflow.add_conditional_edges(
#         "validate",
#         lambda state: "success" if not state.get("validation_errors") else "reflect",
#         {"success": END, "reflect": "parse"}
#     )
#     workflow.add_edge("reflect", "parse")
    
#     app = workflow.compile()
#     return app


# --------------------
from typing import TypedDict, Annotated, Sequence
from langgraph.graph import StateGraph, END
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage
from .schemas import DataType, ValidationError
from .models import get_llm, get_schema_for_type
from .utils import safe_parse_json, format_validation_errors

class AgentState(TypedDict):
    input_data: str
    parsed_json: dict
    validation_errors: list[ValidationError]
    iteration: int
    max_iterations: int
    data_type: DataType
    messages: Annotated[Sequence[BaseMessage], add_messages]


def parse_node(state: AgentState) -> AgentState:
    llm = get_llm()
    schema_cls = get_schema_for_type(state["data_type"])

    prompt = f"""
    Convert this messy data to clean JSON that matches this schema:

    {schema_cls.model_json_schema()}

    Data:
    {state['input_data']}

    Return ONLY the JSON object.
    """
    resp = llm.invoke(prompt)
    state["parsed_json"] = safe_parse_json(resp.content)
    return state


def validate_node(state: AgentState) -> AgentState:
    schema_cls = get_schema_for_type(state["data_type"])
    from pydantic import ValidationError as PydanticError

    try:
        schema_cls(**state["parsed_json"])
        state["validation_errors"] = []
    except PydanticError as e:
        verrors: list[ValidationError] = []
        for err in e.errors():
            verrors.append(
                ValidationError(
                    field=str(err["loc"][0]),
                    message=err["msg"],
                    value=err["input"],
                )
            )
        state["validation_errors"] = verrors
    return state


def reflect_node(state: AgentState) -> AgentState:
    # stop looping if too many tries
    state["iteration"] += 1
    if state["iteration"] >= state["max_iterations"]:
        return state

    llm = get_llm()
    schema_cls = get_schema_for_type(state["data_type"])
    errors_str = format_validation_errors(state["validation_errors"])

    prompt = f"""
    You are a data cleaning assistant.

    Schema:
    {schema_cls.model_json_schema()}

    Current JSON:
    {state['parsed_json']}

    Validation errors:
    {errors_str}

    Fix the JSON so it satisfies the schema.
    Return ONLY the corrected JSON.
    """
    resp = llm.invoke(prompt)
    state["parsed_json"] = safe_parse_json(resp.content)
    return state


def create_validation_workflow(data_type: DataType, max_iterations: int = 5):
    graph = StateGraph(AgentState)

    graph.add_node("parse", parse_node)
    graph.add_node("validate", validate_node)
    graph.add_node("reflect", reflect_node)

    graph.set_entry_point("parse")
    graph.add_edge("parse", "validate")

    # THIS is the important part:
    def route_after_validate(state: AgentState) -> str:
        # if no errors, go to END; otherwise go to reflect
        return "end" if not state["validation_errors"] else "reflect"

    graph.add_conditional_edges(
        "validate",
        route_after_validate,
        {
            "end": END,
            "reflect": "reflect",
        },
    )

    # from reflect always go back to parse
    graph.add_edge("reflect", "parse")

    return graph.compile()
