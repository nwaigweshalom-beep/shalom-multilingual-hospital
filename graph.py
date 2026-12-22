# graph.py - THIS NA LANGGRAPH FILE
# E NO build anything again. E just IMPORT everything and CONNECT them.

from langgraph.graph import START, END, StateGraph

# Import from tool.py
from tool import detect_language, save_name, book_appointment

# Import from agent.py
from agent import State, retrieve_hospital_info, chat_with_node

# BUILD GRAPH - just connect
graph = StateGraph(State)
graph.add_node("detect_language", detect_language)
graph.add_node("save_name", save_name)
graph.add_node("book_appointment", book_appointment)
graph.add_node("retrieve", retrieve_hospital_info)
graph.add_node("chat", chat_with_node)

graph.add_edge(START, "detect_language")
graph.add_edge("detect_language", "save_name")
graph.add_edge("save_name", "book_appointment")
graph.add_edge("book_appointment", "retrieve")
graph.add_edge("retrieve", "chat")
graph.add_edge("chat", END)

app = graph.compile()

# RUN
# RUN
if __name__ == "__main__":
    from langchain_core.messages import HumanMessage, AIMessage

    history = []
    appointment_history = ""
    while True:
        q = input("\nYou: ")
        if q.lower() in ["exit", "quit"]:
            break
        history.append(HumanMessage(content=q))
        result = app.invoke({"messages": history, "appointment_history": appointment_history})
        appointment_history = result.get("appointment_history", appointment_history)
        print("\nAgent:", result["messages"][-1].content)
        print(f"[APPOINTMENT SO FAR: {appointment_history}]")
        # carry full chat go next turn
        history = result["messages"]