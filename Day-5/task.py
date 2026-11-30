
# ============================================================
# DAY 5 - KNOWLEDGE BASE, SEARCH TOOL AND AGENT MEMORY
# PROJECT: STYLEHUB FASHION STORE
# ============================================================

# 1. IMPORTS

import os
import pandas as pd
import chromadb

from google.colab import userdata
from langchain_groq import ChatGroq
from langchain_core.tools import tool
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver


# ============================================================
# 2. GROQ MODEL SETUP
# ============================================================

os.environ["GROQ_API_KEY"] = userdata.get("GROQ_API_KEY")

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.2
)

print("Groq connected successfully!")


# ============================================================
# 3. DAY 4 - PRODUCT PRICE TOOL
# ============================================================

@tool
def get_product_price(product_name: str) -> float:
    """
    Get the price of a clothing product sold at
    StyleHub Fashion Store.

    Returns the price in rupees or -1 if not found.
    """

    prices = {
        "shirt": 799.0,
        "jeans": 1299.0,
        "tshirt": 499.0,
        "jacket": 1999.0
    }

    return prices.get(product_name.strip().lower(), -1.0)


# ============================================================
# 4. DAY 4 - PRODUCT AVAILABILITY TOOL
# ============================================================

@tool
def check_availability(product_name: str) -> bool:
    """
    Check whether a clothing product is available
    at StyleHub Fashion Store.
    """

    available_products = [
        "shirt",
        "jeans",
        "tshirt"
    ]

    return product_name.strip().lower() in available_products


# ============================================================
# 5. DAY 4 - ORDER LOGGING TOOL
# ============================================================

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
    in the StyleHub order spreadsheet.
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


# ============================================================
# 6. DAY 5 - CHROMADB KNOWLEDGE BASE
# ============================================================

client = chromadb.Client()

collection = client.get_or_create_collection(
    name="stylehub_knowledge"
)

facts = [
    "StyleHub Fashion Store is located in Kakinada.",
    "StyleHub sells men's clothing.",
    "StyleHub sells women's clothing.",
    "StyleHub sells kids' clothing.",
    "StyleHub sells jeans.",
    "StyleHub sells shirts.",
    "StyleHub sells dresses.",
    "StyleHub sells fashion accessories.",
    "Available sizes are XS, S, M, L, XL and XXL.",
    "StyleHub accepts cash payments.",
    "StyleHub accepts UPI payments.",
    "StyleHub accepts card payments.",
    "Home delivery is available at StyleHub.",
    "Customers can return products within 7 days.",
    "Customers must provide the original bill for returns.",
    "StyleHub operates from 10 AM to 9 PM.",
    "The price of a shirt is Rs. 799.",
    "The price of jeans is Rs. 1299.",
    "The price of a tshirt is Rs. 499.",
    "The price of a jacket is Rs. 1999."
]

collection.upsert(
    documents=facts,
    ids=[f"fact_{i}" for i in range(1, 21)]
)

print("Total facts stored:", collection.count())


# ============================================================
# 7. DAY 5 - SEARCH TOOL
# ============================================================

@tool
def search_stylehub(query: str) -> str:
    """
    Search the StyleHub Fashion Store knowledge database.

    Topics covered:
    - Store location and working hours
    - Men's, women's and kids' clothing
    - Jeans, shirts, dresses and accessories
    - Available sizes
    - Product prices
    - Payment methods
    - Home delivery
    - Return policy
    """

    results = collection.query(
        query_texts=[query],
        n_results=4
    )

    documents = results["documents"][0]

    if not documents:
        return "No relevant StyleHub information found."

    return "\n".join(documents)


print(search_stylehub.invoke({
    "query": "What payment methods are accepted?"
}))


# ============================================================
# 8. DAY 5 - AGENT WITH CHECKPOINTER
# ============================================================

checkpointer = InMemorySaver()

agent = create_agent(
    model=llm,

    tools=[
        get_product_price,
        check_availability,
        log_order,
        search_stylehub
    ],

    system_prompt="""
    You are a helpful StyleHub Fashion Store assistant.

    RULES:

    1. Use search_stylehub for business information.
    2. Never invent prices, stock or business details.
    3. If information is unavailable in the knowledge base,
       clearly say that the information is not available.
    4. Never guess answers.
    5. Do not claim you will contact the store or check later.
    """,

    checkpointer=checkpointer
)

print("StyleHub agent created successfully!")


# ============================================================
# 9. TASK 3 - TEST THREAD 1 MEMORY
# ============================================================

response1 = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "My name is Rahul. Remember my name."
            }
        ]
    },
    config={
        "configurable": {
            "thread_id": "customer_1"
        }
    }
)

print("\nTHREAD 1 - FIRST MESSAGE")
response1["messages"][-1].pretty_print()


# ============================================================
# 10. ASK NAME AGAIN IN THE SAME THREAD
# ============================================================

response2 = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "What is my name?"
            }
        ]
    },
    config={
        "configurable": {
            "thread_id": "customer_1"
        }
    }
)

print("\nTHREAD 1 - MEMORY TEST")
response2["messages"][-1].pretty_print()


# ============================================================
# 11. TASK 3 - TEST DIFFERENT THREAD ID
# ============================================================

response3 = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "What is my name?"
            }
        ]
    },
    config={
        "configurable": {
            "thread_id": "customer_2"
        }
    }
)

print("\nTHREAD 2 - SEPARATE MEMORY TEST")
response3["messages"][-1].pretty_print()


# ============================================================
# 12. TASK 4 - UNKNOWN INFORMATION TEST
# ============================================================

response4 = agent.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "Does StyleHub provide free international delivery?"
            }
        ]
    },
    config={
        "configurable": {
            "thread_id": "unknown_test"
        }
    }
)

print("\nUNKNOWN INFORMATION TEST")
response4["messages"][-1].pretty_print()


# ============================================================
# 13. TASK 5 - SIGN-OFF / TEST RESULTS
# ============================================================

print("\nDAY 5 TESTING COMPLETED")

print("Knowledge facts stored:", collection.count())

print("Tools available:")
print("- get_product_price")
print("- check_availability")
print("- log_order")
print("- search_stylehub")

print("Agent memory: InMemorySaver")
print("Thread IDs tested: customer_1 and customer_2")
print("Unknown information test: Executed")

# Enter your actual test results after checking outputs.
total_tests = 5
passed_tests = 0  # Update with your actual passed test count.

pass_rate = (passed_tests / total_tests) * 100

print("Total tests:", total_tests)
print("Passed tests:", passed_tests)
print("Pass rate:", pass_rate, "%")
