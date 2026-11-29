# Day 4 – Agentic AI Workshop

## Project: StyleHub Fashion Store

### Task 1: Creating Tools
Converted the two business functions into LangChain `@tool` functions:
- `get_product_price()`
- `check_availability()`

### Task 2: Structured Output
Created a Pydantic model named `StyleHubOrder` with:
- Customer name
- Product name
- Size
- Quantity
- Delivery address

Tested structured output using 5 customer messages.

### Task 3: Order Logging
Created an Excel spreadsheet named `stylehub_orders.xlsx` and a `log_order()` tool to save customer orders.

### Task 4: Tool Description Experiment
Renamed a tool to `tool1` and changed its description to `"does stuff"`. Tested the effect of unclear tool naming and restored the original tool.

### Task 5: Read the Trace
Used `pretty_print()` to inspect the agent execution trace.

**Result:** Successfully executed a StyleHub product-price query using the `get_product_price` tool.

- Model calls: 2
- Tool calls: 1
- Product price returned: ₹1,299

## Technologies Used
- Python
- Google Colab
- LangChain
- Groq
- Pydantic
- Pandas
- Excel
