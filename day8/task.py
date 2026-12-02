"""
Day 8 - StyleHub Multi-Agent Team
Three specialist agents + one supervisor, with a deliberate routing-loop experiment.

Run:
    python task.py

Dependencies:
    pip install -r requirements.txt

This is an educational prototype. It uses sample in-memory inventory and local CSV
storage; it is not connected to a live shop, payment gateway, or real inventory.
"""

from __future__ import annotations

import csv
import re
from pathlib import Path
from typing import TypedDict, Optional, Any

from pydantic import BaseModel, Field, ValidationError
from langgraph.graph import StateGraph, START, END
from langgraph.errors import GraphRecursionError


BASE_DIR = Path(__file__).resolve().parent
TEAM_LOG = BASE_DIR / "team.log"
ORDERS_FILE = BASE_DIR / "orders.csv"

# Demo inventory. Replace this with a database in a real application.
INVENTORY = {
    "shirt": {"price": 799, "sizes": {"S": 3, "M": 4, "L": 5, "XL": 2}},
    "jeans": {"price": 1299, "sizes": {"S": 2, "M": 3, "L": 2, "XL": 1}},
    "t-shirt": {"price": 499, "sizes": {"S": 5, "M": 5, "L": 4, "XL": 2}},
    "jacket": {"price": 1999, "sizes": {"S": 0, "M": 0, "L": 0, "XL": 0}},
}


# ------------------------- CONTRACT / SHARED STATE -------------------------

class StyleHubState(TypedDict):
    # Customer writes; Supervisor and Customer Support read.
    customer_message: str

    # Supervisor writes; conditional router reads.
    next_agent: str

    # Supervisor writes; all specialist agents read.
    intent: str

    # Customer Support writes; Inventory Agent and Order Manager read.
    product_name: Optional[str]

    # Customer Support writes; Inventory Agent and Order Manager read.
    size: Optional[str]

    # Customer Support writes; Order Manager reads.
    quantity: int

    # Customer Support writes; Order Manager reads.
    customer_name: Optional[str]

    # Customer Support writes; Order Manager reads.
    delivery_address: Optional[str]

    # Inventory Agent writes; Order Manager and Supervisor read.
    product_info: Optional[str]

    # Inventory Agent writes; Order Manager and Supervisor read.
    stock_available: bool

    # Order Manager writes; Supervisor and final response read.
    order_details: Optional[dict]

    # Order Manager writes; Supervisor and final response read.
    approval_status: str

    # Customer Support, Inventory Agent, and Order Manager write; Supervisor reads.
    stage: str

    # Specialist agents write; caller reads.
    response: str

    # Each node writes; caller can inspect the workflow trace.
    log: list[str]

    # Caller writes; Order Manager reads to decide whether to save.
    human_approved: bool

    # Caller writes; Order Manager reads to avoid file writes during tests.
    save_orders: bool

    # Caller writes; nodes read to decide whether to append team.log.
    write_log: bool
