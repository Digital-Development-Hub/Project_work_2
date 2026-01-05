from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum

class DataType(str, Enum):
    CUSTOMER = "customer"
    PRODUCT = "product"
    EMPLOYEE = "employee"

class Customer(BaseModel):
    name: str = Field(..., description="Full name, trimmed")
    phone: str = Field(..., description="10 digit phone number")
    age: int = Field(..., ge=18, le=100, description="Age as integer")
    salary: int = Field(..., ge=0, description="Annual salary as integer")
    email: str = Field(..., description="Valid email")

class Product(BaseModel):
    name: str = Field(..., description="Product name")
    price: float = Field(..., ge=0, description="Unit price")
    category: str = Field(..., description="Category or type")
    stock: int = Field(..., ge=0, description="Available quantity in stock")


class Employee(BaseModel):
    name: str = Field(..., description="Employee full name")
    emp_id: str = Field(..., description="Employee ID")
    department: str = Field(..., description="Department name")
    salary: int = Field(..., ge=0, description="Yearly salary")

class ValidationError(BaseModel):
    field: str
    message: str
    value: Any

class AgentIteration(BaseModel):
    iteration: int
    input_data: str
    parsed_json: Dict[str, Any]
    errors: List[ValidationError]
    status: str  # "parsing", "validating", "reflecting", "success", "failed"

class ValidationRequest(BaseModel):
    data: str  # CSV/JSON string
    data_type: DataType = DataType.CUSTOMER
    max_iterations: int = 5

class ValidationResponse(BaseModel):
    success: bool
    iterations: List[AgentIteration]
    final_data: Optional[Dict[str, Any]] = None
    total_iterations: int
    success_rate: float
