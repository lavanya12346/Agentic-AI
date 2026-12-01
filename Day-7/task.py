
import csv
import os
from typing import TypedDict

from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command


# ---------------------------------------
# 1. PYDANTIC MODEL: HAND-OFF BETWEEN ROLES
# ---------------------------------------

class StyleHubOrder(BaseModel):
    customer_name: str = Field(description="Customer name")
    product_name: str = Field(description="Clothing product")
    size: str = Field(description="Product size")
    quantity: int = Field(gt=0, description="Number of items")
    delivery_address: str = Field(description="Delivery address")


# ---------------------------------------
# 2. GRAPH STATE
# ---------------------------------------

class StyleHubState(TypedDict):
    customer_message: str
    order_data: dict
    order: dict
    manager_note: str
    approved: bool
    status: str


CSV_FILE = "stylehub_orders.csv"


# ---------------------------------------
# 3. SAVE ORDER FUNCTION
# ---------------------------------------

def save_order(order: dict):
    """Save an approved StyleHub order to the CSV file."""

    file_exists = os.path.exists(CSV_FILE)

    with open(CSV_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "customer_name",
                "product_name",
                "size",
                "quantity",
                "delivery_address"
            ]
        )

        if not file_exists:
            writer.writeheader()

        writer.writerow(order)

    print("Order saved successfully!")


# ---------------------------------------
# 4. NODE 1: CUSTOMER SUPPORT AGENT
# ---------------------------------------

def customer_support_node(state: StyleHubState):
    print("\nCUSTOMER SUPPORT AGENT")
    print("Customer:", state["customer_message"])

    order = StyleHubOrder(**state["order_data"])

    print("Order details collected successfully.")

    return {"order": order.model_dump()}


# ---------------------------------------
# 5. NODE 2: ORDER MANAGER
# ---------------------------------------

def order_manager_node(state: StyleHubState):
    print("\nORDER MANAGER")

    order = StyleHubOrder(**state["order"])

    note = (
        f"Order checked for {order.customer_name}: "
        f"{order.quantity} {order.product_name}(s), "
        f"size {order.size}."
    )

    print(note)

    return {"manager_note": note}


# ---------------------------------------
# 6. NODE 3: HUMAN APPROVAL
# ---------------------------------------

def approval_node(state: StyleHubState):
    print("\nWAITING FOR HUMAN APPROVAL")

    # INTENTIONAL BUG FOR DAY 7 EXPERIMENT
    save_order(state["order"])

    decision = interrupt({
        "message": "Do you approve this StyleHub order?",
        "order": state["order"],
        "options": ["yes", "no"]
    })

    approved = str(decision).strip().lower() in ("yes", "y", "approve")

    if approved:
        print("Human approved the order.")
        return {"approved": True, "status": "Approved"}

    print("Human rejected the order.")
    return {"approved": False, "status": "Rejected"}


# ---------------------------------------
# 7. NODE 4: SAVE APPROVED ORDER
# ---------------------------------------

def save_order_node(state: StyleHubState):
    print("\nSAVE ORDER NODE")

    if state["approved"]:
        save_order(state["order"])
        return {"status": "Order saved successfully"}

    return {"status": "Order was not saved"}


# ---------------------------------------
# 8. CONDITIONAL ROUTING
# ---------------------------------------

def route_approval(state: StyleHubState):
    if state["approved"]:
        return "save"
    return "end"


# ---------------------------------------
# 9. BUILD FOUR-NODE GRAPH
# ---------------------------------------

builder = StateGraph(StyleHubState)

builder.add_node("customer_support", customer_support_node)
builder.add_node("order_manager", order_manager_node)
builder.add_node("approval", approval_node)
builder.add_node("save_order", save_order_node)

builder.add_edge(START, "customer_support")
builder.add_edge("customer_support", "order_manager")
builder.add_edge("order_manager", "approval")

builder.add_conditional_edges(
    "approval",
    route_approval,
    {
        "save": "save_order",
        "end": END
    }
)

builder.add_edge("save_order", END)

checkpointer = InMemorySaver()
graph = builder.compile(checkpointer=checkpointer)

print("\nStyleHub Day 7 graph created successfully!")


# ---------------------------------------
# 10. TEST YES AND NO APPROVAL PATHS
# ---------------------------------------

def test_order(thread_id, decision):

    order_input = {
        "customer_message": "I want to order a shirt.",
        "order_data": {
            "customer_name": "Rahul",
            "product_name": "Shirt",
            "size": "L",
            "quantity": 2,
            "delivery_address": "Kakinada"
        },
        "order": {},
        "manager_note": "",
        "approved": False,
        "status": "Pending"
    }

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    print("\n================================")
    print("TEST:", decision.upper())
    print("================================")

    # First run pauses at interrupt()
    result = graph.invoke(order_input, config)

    print("\nApproval request:")
    print(result["__interrupt__"])

    # Resume with human decision
    final_result = graph.invoke(
        Command(resume=decision),
        config
    )

    print("\nFinal status:", final_result["status"])


# Start with a clean CSV file for the two tests
if os.path.exists(CSV_FILE):
    os.remove(CSV_FILE)

# Test YES path
test_order("stylehub_yes_test", "yes")

# Test NO path
test_order("stylehub_no_test", "no")


# ---------------------------------------
# 11. COUNT SAVED ORDERS
# ---------------------------------------

if os.path.exists(CSV_FILE):
    with open(CSV_FILE, "r", encoding="utf-8") as file:
        row_count = sum(1 for row in csv.DictReader(file))
else:
    row_count = 0

print("\n========== TEST SUMMARY ==========")
print("Approved order rows:", row_count)
print("Expected rows: 1")
print("YES path: Order should be saved")
print("NO path: Order should not be saved")
print("==================================")
