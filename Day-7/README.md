\# Day 7 - StyleHub Human Approval Workflow



\## Project

Order management workflow using Python, Pydantic and LangGraph.



\## Two Roles

1\. Customer Support Agent: Collects customer order details.

2\. Order Manager: Validates orders and requests human approval.



\## Pydantic Model

StyleHubOrder validates customer name, product, size, quantity and delivery address.



\## Four Nodes

1\. Customer Support

2\. Order Manager

3\. Human Approval

4\. Save Order



\## Approval

\- YES: Save order.

\- NO: Reject order without saving.



\## Break-It Experiment

Moving save\_order() before interrupt() causes duplicate saves because the interrupted node restarts when resumed.



\## Technologies

Python, LangGraph, Pydantic and CSV.

