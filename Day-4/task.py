
# DAY 4 - AGENTIC AI WORKSHOP
# Project: StyleHub Fashion Store

# --------------------------------
# 1. IMPORT REQUIRED LIBRARIES
# --------------------------------

import os
import pandas as pd

from pydantic import BaseModel, Field
from langchain_core.tools import tool
from langchain_groq import ChatGroq
from langchain.agents import create_agent
from google.colab import userdata


# --------------------------------
# 2. GROQ MODEL CONNECTION
# --------------------------------

os.environ["GROQ_API_KEY"] = userdata.get("GROQ_API_KEY")

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.2
)


# --------------------------------
# 3. TASK 1 - CREATE TOOLS
# --------------------------------

@tool
def get_product_price(product_name: str) -> float:
    """
    Get the price of a clothing product sold at
    StyleHub Fashion Store.

    Returns the price in rupees.
    Returns -1.0 if the product is not found.
    """
    prices = {
        "shirt": 799.0,
        "jeans": 1299.0,
        "tshirt": 499.0,
        "jacket": 1999.0
    }

    return prices.get(product_name.strip().lower(), -1.0)


@tool
def check_availability(product_name: str) -> bool:
    """
    Check whether a clothing product is available
    in stock at StyleHub Fashion Store.

    Returns True if available, otherwise False.
    """
    available_products = [
        "shirt",
        "jeans",
        "tshirt"
    ]

    return product_name.strip().lower() in available_products


# Test tools
print("TASK 1 - TOOL TESTING")

print(get_product_price.invoke({
    "product_name": "shirt"
}))

print(check_availability.invoke({
    "product_name": "shirt"
}))


# --------------------------------
# 4. TASK 2 - PYDANTIC MODEL
# --------------------------------

class StyleHubOrder(BaseModel):
    customer_name: str = Field(
        description="Name of the customer"
    )

    product_name: str = Field(
        description="Clothing product and its colour, if mentioned"
    )

    size: str = Field(
        description="Clothing size such as XS, S, M, L, XL or XXL"
    )

    quantity: int = Field(
        description="Number of products ordered"
    )

    delivery_address: str = Field(
        description="Customer's delivery location or address"
    )


structured_llm = llm.with_structured_output(StyleHubOrder)


# Test with 5 messy customer messages
print("\nTASK 2 - STRUCTURED OUTPUT TESTING")

messages = [
    """Hi, I'm Rahul. I want to buy 2 blue jeans
    in size XL. Please deliver them to Kakinada.""",

    """Hey, this is Priya. Need one red shirt
    size M. Send it to Hyderabad.""",

    """My name is Arjun, I want 3 black tshirts
    in L size. Deliver to Vijayawada.""",

    """My name is Sneha. I need 2 jackets
    in size XXL. Deliver them to Kakinada.""",

    """This is Ravi. I need one pair of blue jeans
    in size S. My address is Rajahmundry."""
]

for msg in messages:
    result = structured_llm.invoke(msg)
    print(result)
    print("-" * 50)


# --------------------------------
# 5. TASK 3 - EXCEL ORDER SHEET
# --------------------------------

FILE_NAME = "stylehub_orders.xlsx"

columns = [
    "customer_name",
    "product_name",
    "size",
    "quantity",
    "delivery_address"
]

if not os.path.exists(FILE_NAME):
    pd.DataFrame(columns=columns).to_excel(
        FILE_NAME,
        index=False
    )


@tool
def log_order(
    customer_name: str,
    product_name: str,
    size: str,
    quantity: int,
    delivery_address: str
) -> str:
    """
    Save a customer's clothing order
    in the StyleHub Excel order spreadsheet.
    """
    df = pd.read_excel(FILE_NAME)

    new_order = pd.DataFrame([{
        "customer_name": customer_name,
        "product_name": product_name,
        "size": size,
        "quantity": quantity,
        "delivery_address": delivery_address
    }])

    df = pd.concat(
        [df, new_order],
        ignore_index=True
    )

    df.to_excel(FILE_NAME, index=False)

    return "Order saved successfully!"


# Test order logging
print("\nTASK 3 - ORDER LOGGING")

print(log_order.invoke({
    "customer_name": "Rahul",
    "product_name": "blue jeans",
    "size": "XL",
    "quantity": 2,
    "delivery_address": "Kakinada"
}))

print(pd.read_excel(FILE_NAME))


# --------------------------------
# 6. TASK 4 - BREAK THE TOOL
# --------------------------------

@tool("tool1")
def tool1(product_name: str) -> float:
    """does stuff"""
    return get_product_price.invoke({
        "product_name": product_name
    })


print("\nTASK 4 - TOOL RENAMING")

print("Tool name:", tool1.name)
print("Tool description:", tool1.description)


# Restore original tool
@tool
def get_product_price(product_name: str) -> float:
    """
    Get the price of a clothing product sold at
    StyleHub Fashion Store in rupees.
    Returns -1.0 if the product is not found.
    """
    prices = {
        "shirt": 799.0,
        "jeans": 1299.0,
        "tshirt": 499.0,
        "jacket": 1999.0
    }

    return prices.get(product_name.strip().lower(), -1.0)


print("Restored price tool:",
      get_product_price.invoke({"product_name": "shirt"}))


# --------------------------------
# 7. TASK 5 - AGENT TRACE
# --------------------------------

agent = create_agent(
    model=llm,
    tools=[
        get_product_price,
        check_availability,
        log_order
    ],
    system_prompt=(
        "You are a helpful StyleHub assistant. "
        "Use tools when customers ask about "
        "product prices or availability."
    )
)

result = agent.invoke({
    "messages": [
        {
            "role": "user",
            "content": "What is the price of jeans at StyleHub?"
        }
    ]
})


print("\nTASK 5 - AGENT EXECUTION TRACE")

for message in result["messages"]:
    message.pretty_print()


# --------------------------------
# 8. FINAL RESULT
# --------------------------------

print("\nDAY 4 WORKSHOP COMPLETED SUCCESSFULLY!")
