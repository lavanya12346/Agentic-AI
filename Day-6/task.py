
# ============================================================
# DAY 6 - LANGGRAPH WORKFLOW AND CONDITIONAL ROUTING
# PROJECT: STYLEHUB FASHION STORE
# ============================================================

from typing import TypedDict, Literal
from langgraph.graph import StateGraph, START, END
from IPython.display import Image, display


# ============================================================
# TASK 1: DEFINE STATE USING TYPEDDICT
# ============================================================

class StyleHubState(TypedDict):
    customer_message: str
    intent: Literal["product", "order", "general"]
    response: str


# ============================================================
# TASK 2: CLASSIFIER NODE
# ============================================================

def classify_node(state: StyleHubState):
    """
    Identify the customer's intent based on their message.
    """

    message = state["customer_message"].lower()

    order_words = [
        "order", "buy", "purchase", "place an order",
        "want to get", "book"
    ]

    product_words = [
        "price", "cost", "available", "stock",
        "size", "shirt", "jeans", "tshirt",
        "jacket", "dress", "product"
    ]

    if any(word in message for word in order_words):
        intent = "order"

    elif any(word in message for word in product_words):
        intent = "product"

    else:
        intent = "general"

    print("Classified intent:", intent)

    return {"intent": intent}


# ============================================================
# TASK 3: PRODUCT NODE
# ============================================================

def product_node(state: StyleHubState):
    """
    Handle product-related questions.
    """

    message = state["customer_message"].lower()

    if "shirt" in message:
        answer = "The price of a shirt at StyleHub is Rs. 799."

    elif "jeans" in message:
        answer = "The price of jeans at StyleHub is Rs. 1299."

    elif "tshirt" in message or "t-shirt" in message:
        answer = "The price of a tshirt at StyleHub is Rs. 499."

    elif "jacket" in message:
        answer = "The price of a jacket at StyleHub is Rs. 1999."

    else:
        answer = (
            "StyleHub offers men's wear, women's wear, "
            "kids' wear, jeans, shirts, dresses and accessories. "
            "Please specify the product for more details."
        )

    return {"response": answer}


# ============================================================
# TASK 4: ORDER NODE
# ============================================================

def order_node(state: StyleHubState):
    """
    Handle customer order-related requests.
    """

    answer = (
        "Welcome to StyleHub! We can help you place an order. "
        "Please provide your name, product, size, quantity "
        "and delivery address."
    )

    return {"response": answer}


# ============================================================
# TASK 5: GENERAL ENQUIRY NODE
# ============================================================

def general_node(state: StyleHubState):
    """
    Handle general business-related questions.
    """

    message = state["customer_message"].lower()

    if "location" in message or "where" in message:
        answer = "StyleHub Fashion Store is located in Kakinada."

    elif "time" in message or "hours" in message or "open" in message:
        answer = "StyleHub is open from 10 AM to 9 PM."

    elif "payment" in message or "pay" in message:
        answer = "StyleHub accepts cash, UPI and card payments."

    elif "delivery" in message:
        answer = "Home delivery is available at StyleHub."

    elif "return" in message or "refund" in message:
        answer = (
            "Returns are accepted within 7 days "
            "with the original bill."
        )

    else:
        answer = (
            "Welcome to StyleHub Fashion Store! "
            "We can help with store location, timings, "
            "payments, delivery and return policy."
        )

    return {"response": answer}


# ============================================================
# TASK 6: CONDITIONAL ROUTER
# ============================================================

def route_intent(
    state: StyleHubState
) -> Literal["product", "order", "general"]:
    """
    Route the workflow to the correct node based on intent.
    """

    return state["intent"]


# ============================================================
# TASK 7: BUILD LANGGRAPH WORKFLOW
# ============================================================

builder = StateGraph(StyleHubState)

# Add nodes
builder.add_node("classify", classify_node)
builder.add_node("product_node", product_node)
builder.add_node("order_node", order_node)
builder.add_node("general_node", general_node)

# Start with classifier
builder.add_edge(START, "classify")

# Add conditional routing
builder.add_conditional_edges(
    "classify",
    route_intent,
    {
        "product": "product_node",
        "order": "order_node",
        "general": "general_node"
    }
)

# Connect all branches to END
builder.add_edge("product_node", END)
builder.add_edge("order_node", END)
builder.add_edge("general_node", END)

# Compile graph
graph = builder.compile()

print("StyleHub LangGraph workflow created successfully!")


# ============================================================
# TASK 8: VISUALIZE THE GRAPH
# ============================================================

print("Displaying StyleHub workflow graph...")

display(
    Image(graph.get_graph().draw_mermaid_png())
)


# ============================================================
# TASK 9: TEST EVERY CONDITIONAL BRANCH
# ============================================================

test_messages = [
    {
        "message": "What is the price of a shirt?",
        "expected": "product"
    },
    {
        "message": "I want to place an order for jeans.",
        "expected": "order"
    },
    {
        "message": "Where is StyleHub located?",
        "expected": "general"
    }
]

passed_tests = 0

for i, test in enumerate(test_messages, start=1):

    print("\n====================================")
    print("TEST", i)
    print("Customer:", test["message"])
    print("Expected branch:", test["expected"])
    print("STREAMED OUTPUT:")
    print("====================================")

    final_state = None

    # Stream each graph update
    for update in graph.stream(
        {
            "customer_message": test["message"],
            "intent": "general",
            "response": ""
        },
        stream_mode="updates"
    ):
        print(update)

        # Keep the latest state update
        for node_update in update.values():
            if isinstance(node_update, dict):
                if "intent" in node_update:
                    final_state = {
                        **(final_state or {}),
                        "intent": node_update["intent"]
                    }

                if "response" in node_update:
                    final_state = {
                        **(final_state or {}),
                        "response": node_update["response"]
                    }

    # Check the actual selected branch
    if final_state and final_state.get("intent") == test["expected"]:
        passed_tests += 1
        print("TEST PASSED")
    else:
        print("TEST FAILED")

    print("Final response:", final_state.get("response") if final_state else "No response")


# ============================================================
# TASK 10: TEST SUMMARY
# ============================================================

total_tests = len(test_messages)

pass_rate = (passed_tests / total_tests) * 100

print("\n====================================")
print("DAY 6 TEST SUMMARY")
print("====================================")
print("Total tests:", total_tests)
print("Passed tests:", passed_tests)
print("Failed tests:", total_tests - passed_tests)
print("Pass rate:", pass_rate, "%")

if passed_tests == total_tests:
    print("All workflow branches tested successfully!")
else:
    print("Review the failed branches and try again.")
