# Day 6 – LangGraph Workflow and Conditional Routing

## Project
StyleHub Fashion Store – Intelligent Customer Support Agent

## 1. Workflow Design
Designed a customer-support workflow with three branches:
- Product enquiries
- Order enquiries
- General enquiries

## 2. State Management
Created a TypedDict named `StyleHubState` containing:
- customer_message
- intent
- response

## 3. Intent Classification
Created a classifier using Literal intents:
- product
- order
- general

## 4. LangGraph Workflow
Created a graph using LangGraph with:
- Classifier node
- Product node
- Order node
- General enquiry node
- Conditional routing
- Start and End connections

## 5. Graph Visualization
Visualized the workflow using Mermaid graph rendering in Google Colab and compared it with the paper workflow.

## 6. Branch Testing
Tested all three branches using customer messages and streamed graph updates.

## 7. Technologies Used
- Python
- TypedDict
- LangGraph
- Google Colab

## Conclusion
Successfully designed a conditional customer-support workflow for StyleHub Fashion Store using LangGraph.
