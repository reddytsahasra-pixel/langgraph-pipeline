
from typing import TypedDict, Annotated
import operator
from langgraph.graph import StateGraph, END
from langchain_core.messages import HumanMessage, AIMessage
from langchain_google_genai import ChatGoogleGenerativeAI
from google.colab import userdata

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash",
    google_api_key=userdata.get("GEMINI_API_KEY")
)

class InterviewState(TypedDict):
    messages: Annotated[list, operator.add]
    job_description: str
    candidate_info: str
    jd_analysis: str
    experience_mapping: str
    behavioral_evaluation: str
    technical_evaluation: str
    final_report: str


def jd_analyst(state):
    prompt = f"Analyze JD:\n{state['job_description']}"
    res = llm.invoke([HumanMessage(content=prompt)])
    return {"jd_analysis": res.content, "messages": [AIMessage(content=res.content)]}


def experience_mapper(state):
    prompt = f"Compare candidate with JD"
    res = llm.invoke([HumanMessage(content=prompt)])
    return {"experience_mapping": res.content, "messages": [AIMessage(content=res.content)]}


def behavioral(state):
    res = llm.invoke([HumanMessage(content="Behavioral questions")])
    return {"behavioral_evaluation": res.content}


def technical(state):
    res = llm.invoke([HumanMessage(content="Technical questions")])
    return {"technical_evaluation": res.content}


def final_report(state):
    res = llm.invoke([HumanMessage(content="Final report generation")])
    return {"final_report": res.content}


workflow = StateGraph(InterviewState)

workflow.add_node("jd", jd_analyst)
workflow.add_node("exp", experience_mapper)
workflow.add_node("beh", behavioral)
workflow.add_node("tech", technical)
workflow.add_node("final", final_report)

workflow.set_entry_point("jd")

workflow.add_edge("jd", "exp")
workflow.add_edge("exp", "beh")
workflow.add_edge("beh", "tech")
workflow.add_edge("tech", "final")
workflow.add_edge("final", END)

app = workflow.compile()

result = app.invoke({
    "messages": [],
    "job_description": input("JD: "),
    "candidate_info": input("Candidate: "),
    "jd_analysis": "",
    "experience_mapping": "",
    "behavioral_evaluation": "",
    "technical_evaluation": "",
    "final_report": ""
})

print(result["final_report"])