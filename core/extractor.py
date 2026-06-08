# Extract Action Items, Key Insights, and Questions from any video/meeting transcript

from langchain_mistralai import ChatMistralAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnableLambda
from dotenv import load_dotenv
import os

load_dotenv()

def get_llm():
    return ChatMistralAI(
        model="mistral-small-latest",
        mistral_api_key=os.getenv("MISTRAL_API_KEY"),
        temperature=0.2,
    )


# Create a reusable LangChain pipeline
# Text -> Prompt -> LLM -> String Output
def build_chain(system_prompt: str):
    llm = get_llm()

    # Create prompt with system and user messages
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        ("human", "{text}")
    ])

    return RunnableLambda(lambda x: {"text": x}) | prompt | llm | StrOutputParser()


# Extract action items OR key takeaways depending on content type
def extract_action_items(transcript: str) -> str:
    chain = build_chain(
        "You are an expert content analyst. Analyze the transcript below — it could be a meeting, "
        "lecture, tutorial, podcast, YouTube video, or any other spoken content.\n\n"
        "If it is a MEETING or DISCUSSION: extract action items (task, owner, deadline).\n"
        "If it is a VIDEO, LECTURE, or TUTORIAL: extract the key takeaways or actionable learnings "
        "a viewer should remember or apply. For each provide:\n"
        "- What to do / learn / apply\n"
        "- Why it matters (one line)\n\n"
        "Format as a numbered list. Be specific — pull real points from the content, "
        "not generic observations. Minimum 3 points if the content has substance."
    )
    return chain.invoke(transcript)


# Extract key decisions (meetings) OR main topics/concepts covered (videos)
def extract_key_decisions(transcript: str) -> str:
    chain = build_chain(
        "You are an expert content analyst. Analyze the transcript below — it could be a meeting, "
        "lecture, tutorial, podcast, YouTube video, or any other spoken content.\n\n"
        "If it is a MEETING: extract the key decisions made.\n"
        "If it is a VIDEO, LECTURE, or TUTORIAL: extract the main concepts, topics, or conclusions "
        "covered in the content.\n\n"
        "Format as a numbered list. Be specific and concrete — pull actual points from the transcript. "
        "Minimum 3 points if the content has substance."
    )
    return chain.invoke(transcript)


# Extract open questions (meetings) OR questions raised / topics to explore further (videos)
def extract_questions(transcript: str) -> str:
    chain = build_chain(
        "You are an expert content analyst. Analyze the transcript below — it could be a meeting, "
        "lecture, tutorial, podcast, YouTube video, or any other spoken content.\n\n"
        "If it is a MEETING: extract unresolved questions or follow-up topics.\n"
        "If it is a VIDEO, LECTURE, or TUTORIAL: extract questions raised by the speaker, "
        "topics left open for further exploration, or things a viewer might want to research next.\n\n"
        "Format as a numbered list. If genuinely nothing found, say so — but look carefully first."
    )
    return chain.invoke(transcript)