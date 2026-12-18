import re
from typing import Literal
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from src.agents.policy_agent import run_policy_agent
from src.agents.tool_agent import run_agent
from src.memory.session_memory import get_history, save_turn
load_dotenv()
# Allowed routing options
class AgentRoute(BaseModel):
    agent: Literal[
        "policy_agent",
        "claims_agent",
        "direct"
    ] = Field(description="Agent selected for the user's question")
# Gemini supervisor
llm = ChatGoogleGenerativeAI(
    model="gemini-3.5-flash-lite"
)
router = llm.with_structured_output(AgentRoute)
def supervisor_agent(question, session_id="default"):

    question = question.strip()
    text = question.lower()

    history = get_history(session_id)

    def finish(result):
        if "error" not in result and result.get("answer"):
            save_turn(session_id, question, result["answer"])
        return result

    # Handle previous-question memory requests
    memory_phrases = [
        "previous question",
        "last question",
        "what did i ask",
        "what was my question",
        "what did i say earlier"
    ]

    if any(phrase in text for phrase in memory_phrases):

        if history:
            previous_question = history[-1]["question"]

            return finish({
                "answer": f'Your previous question was: "{previous_question}"',
                "agent": "supervisor"
            })

        return finish({
            "answer": "You haven't asked any previous questions in this session.",
            "agent": "supervisor"
        })

    # Greetings
    if text in ["hi", "hello", "hey"]:

        return finish({
            "answer": "Hello! How can I help with your insurance?",
            "agent": "supervisor"
        })

    # Capability questions
    if text in [
        "how can you help me",
        "what can you do",
        "what do you do"
    ]:

        return finish({
            "answer": (
                "I'm your KnowledgeHub Insurance Assistant. "
                "I can explain insurance policies, check claim details, "
                "and calculate indicative repair estimates."
            ),
            "agent": "supervisor"
        })

    # Explicit Claim ID routing
    claim_id = re.search(
        r"\bCLM-[A-Za-z0-9]+\b",
        question,
        re.IGNORECASE
    )

    if claim_id:
        selected_agent = "claims_agent"

    else:
        recent_history = "\n".join(
            f"User: {item['question']}\nAssistant: {item['answer']}"
            for item in history[-5:]
        )

        routing_prompt = f"""
        You are a supervisor for an insurance assistant.

        Select exactly one agent:

        policy_agent:
        Questions about insurance policies, coverage wording,
        exclusions, claim procedures and required documents.

        claims_agent:
        Questions about claim status, repair estimates,
        claim-specific coverage checks and vehicle damage.

        direct:
        Greetings, general capabilities and questions
        unrelated to insurance.

        Use conversation history to understand follow-up questions.

        Never invent claim IDs or claim information.

        Conversation History:
        {recent_history}

        User Question:
        {question}
        """

        try:
            decision = router.invoke(routing_prompt)
            selected_agent = decision.agent

        except Exception:
            return {
                "answer": (
                    "I couldn't process your question right now. "
                    "Please try again."
                ),
                "agent": "supervisor"
            }

    # Claims Agent
    if selected_agent == "claims_agent":

        result = run_agent(question)

        return finish({
            **result,
            "agent": "claims_agent"
        })

    # Policy Agent
    if selected_agent == "policy_agent":

        result = run_policy_agent(question, session_id)

        return finish({
            **result,
            "agent": "policy_agent"
        })

    # Direct response
    return finish({
        "answer": (
            "I'm your KnowledgeHub Insurance Assistant. "
            "I can help explain insurance policies, check claims, "
            "and calculate indicative repair estimates. "
            "What would you like help with?"
        ),
        "agent": "supervisor"
    })
if __name__ == "__main__":
    questions = [   
        "What is the status of CLM-1004?"
    ]
    for question in questions:
        result = supervisor_agent(question)
        print("\nQuestion:", question)
        print("Selected Agent:", result["agent"])
        print("Answer:", result["answer"])
