import logging
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any, Dict, List, Optional, Set

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st

from chat_agent.agent import AgentResponse, DifyAgent
from chat_agent.dify_client import DifyChatClient, DifyConfig
from chat_agent.knowledge_client import (
    DifyKnowledgeClient,
    DifyKnowledgeClientError,
    DifyKnowledgeConfig,
)

logger = logging.getLogger(__name__)


def _inject_chat_styles() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');

        * {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        }

        .chat-scroll {
            max-height: 70vh;
            overflow-y: auto;
            padding-right: 0.5rem;
        }

        .landing-header {
            text-align: center !important;
            margin-bottom: 3rem;
            padding: 2rem 0;
        }

        .landing-header * {
            text-align: center !important;
        }

        .landing-title {
            font-size: 2.5rem;
            font-weight: 700;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            background-clip: text;
            margin-bottom: 0.5rem;
            letter-spacing: -0.02em;
        }

        .landing-subtitle {
            font-size: 1.1rem;
            color: #64748b;
            font-weight: 500;
            margin-bottom: 0.5rem;
        }

        .landing-description {
            font-size: 0.95rem;
            color: #94a3b8;
            max-width: 700px;
            margin: 0 auto !important;
            line-height: 1.6;
            text-align: center !important;
            display: block;
            padding: 0 2rem;
        }

        .persona-container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 0 1rem;
        }

        .persona-card {
            border: 2px solid #e2e8f0;
            border-radius: 16px;
            padding: 28px;
            background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
            transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
            cursor: pointer;
            height: 550px;
            display: flex;
            flex-direction: column;
            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -1px rgba(0, 0, 0, 0.03);
            overflow-y: auto;
            position: relative;
        }

        .persona-card::before {
            content: '';
            position: absolute;
            top: 0;
            left: 0;
            right: 0;
            height: 4px;
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            border-radius: 16px 16px 0 0;
            opacity: 0;
            transition: opacity 0.3s ease;
        }

        .persona-card:hover {
            border-color: #667eea;
            box-shadow: 0 20px 25px -5px rgba(102, 126, 234, 0.15), 0 10px 10px -5px rgba(118, 75, 162, 0.08);
            transform: translateY(-4px) scale(1.01);
        }

        .persona-card:hover::before {
            opacity: 1;
        }

        .persona-card.selected {
            border-color: #667eea;
            background: linear-gradient(135deg, #f0f4ff 0%, #e8f0ff 100%);
            box-shadow: 0 20px 25px -5px rgba(102, 126, 234, 0.2), 0 10px 10px -5px rgba(118, 75, 162, 0.1);
            transform: scale(1.02);
        }

        .persona-card.selected::before {
            opacity: 1;
        }

        .persona-avatar {
            font-size: 64px;
            text-align: center;
            margin-bottom: 16px;
            filter: drop-shadow(0 4px 6px rgba(0, 0, 0, 0.1));
            animation: float 3s ease-in-out infinite;
        }

        @keyframes float {
            0%, 100% { transform: translateY(0px); }
            50% { transform: translateY(-10px); }
        }

        .persona-title {
            font-size: 24px;
            font-weight: 700;
            color: #1e293b;
            margin-bottom: 8px;
            text-align: center;
            letter-spacing: -0.01em;
        }

        .persona-subtitle {
            font-size: 15px;
            color: #667eea;
            margin-bottom: 20px;
            text-align: center;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            font-size: 13px;
        }

        .persona-details {
            font-size: 14.5px;
            line-height: 1.8;
            color: #475569;
            font-weight: 500;
            flex-grow: 1;
            text-align: justify;
            padding: 16px;
            background: rgba(255, 255, 255, 0.6);
            border-radius: 12px;
            border: 1px solid #f1f5f9;
        }

        .persona-details p {
            margin: 0;
        }

        /* Custom scrollbar for persona cards */
        .persona-card::-webkit-scrollbar {
            width: 6px;
        }

        .persona-card::-webkit-scrollbar-track {
            background: #f1f5f9;
            border-radius: 10px;
        }

        .persona-card::-webkit-scrollbar-thumb {
            background: #cbd5e1;
            border-radius: 10px;
        }

        .persona-card::-webkit-scrollbar-thumb:hover {
            background: #94a3b8;
        }

        /* Enhanced button styles */
        .stButton > button {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%) !important;
            color: white !important;
            border: none !important;
            border-radius: 12px !important;
            padding: 12px 24px !important;
            font-weight: 600 !important;
            font-size: 15px !important;
            transition: all 0.3s ease !important;
            box-shadow: 0 4px 6px -1px rgba(102, 126, 234, 0.3) !important;
            letter-spacing: 0.02em !important;
        }

        .stButton > button:hover {
            transform: translateY(-2px) !important;
            box-shadow: 0 10px 15px -3px rgba(102, 126, 234, 0.4) !important;
        }

        .stButton > button:active {
            transform: translateY(0px) !important;
        }

        /* Divider styling */
        hr {
            margin: 2rem 0;
            border: none;
            height: 1px;
            background: linear-gradient(90deg, transparent, #e2e8f0, transparent);
        }

        /* Badge styling */
        .persona-badge {
            display: inline-block;
            padding: 4px 12px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 20px;
            font-size: 11px;
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            margin-top: 8px;
        }

        /* Responsive design */
        @media (max-width: 768px) {
            .landing-title {
                font-size: 2rem;
            }
            .persona-card {
                height: auto;
                min-height: 450px;
            }
        }

        /* Smooth page load animation */
        @keyframes fadeIn {
            from {
                opacity: 0;
                transform: translateY(20px);
            }
            to {
                opacity: 1;
                transform: translateY(0);
            }
        }

        .persona-container {
            animation: fadeIn 0.6s ease-out;
        }

        .landing-header {
            animation: fadeIn 0.8s ease-out;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _ensure_session_state() -> None:
    if "messages" not in st.session_state:
        st.session_state.messages: List[Dict[str, Any]] = []
    if "agent" not in st.session_state:
        st.session_state.agent: Optional[DifyAgent] = None
    if "user_email" not in st.session_state:
        st.session_state.user_email = ""
    if "history_loaded" not in st.session_state:
        st.session_state.history_loaded = False
    if "knowledge_client" not in st.session_state:
        st.session_state.knowledge_client: Optional[DifyKnowledgeClient] = None
    if "knowledge_available" not in st.session_state:
        st.session_state.knowledge_available = True
    if "user_name" not in st.session_state:
        st.session_state.user_name = ""
    if "context_history" not in st.session_state:
        st.session_state.context_history: List[Dict[str, Any]] = []
    if "greeted" not in st.session_state:
        st.session_state.greeted = False
    if "pending_hie_related" not in st.session_state:
        st.session_state.pending_hie_related = True
    if "selected_persona" not in st.session_state:
        st.session_state.selected_persona = None
    if "consent_shown" not in st.session_state:
        st.session_state.consent_shown = False
    if "selected_topic" not in st.session_state:
        st.session_state.selected_topic = None
    if "show_appointment_form" not in st.session_state:
        st.session_state.show_appointment_form = False
    if "appointments_cache" not in st.session_state:
        st.session_state.appointments_cache: List[Dict[str, Any]] = []
    if "appointments_loaded" not in st.session_state:
        st.session_state.appointments_loaded = False
    if "preparation_offer_shown" not in st.session_state:
        st.session_state.preparation_offer_shown = False
    if "preparation_appointment" not in st.session_state:
        st.session_state.preparation_appointment: Optional[Dict[str, Any]] = None


# Appointment type options
APPOINTMENT_TYPES = [
    "Neonatologist Follow-up",
    "Physical Therapy",
    "Occupational Therapy",
    "Speech Therapy",
    "Neurology Appointment",
    "MRI/Imaging",
    "IEP Meeting",
    "Early Intervention Review",
    "Other",
]

# Color mapping for appointment types
APPOINTMENT_COLORS = {
    "Neonatologist Follow-up": "#4CAF50",  # Green
    "Physical Therapy": "#2196F3",          # Blue
    "Occupational Therapy": "#9C27B0",      # Purple
    "Speech Therapy": "#FF9800",            # Orange
    "Neurology Appointment": "#F44336",     # Red
    "MRI/Imaging": "#00BCD4",               # Cyan
    "IEP Meeting": "#FFEB3B",               # Yellow
    "Early Intervention Review": "#E91E63", # Pink
    "Other": "#607D8B",                     # Gray
}

def _bootstrap_agent() -> DifyAgent:
    if st.session_state.agent is None:
        config = DifyConfig.from_env()
        st.session_state.agent = DifyAgent(DifyChatClient(config))
    return st.session_state.agent


def _ensure_knowledge_client() -> None:
    if st.session_state.knowledge_client or not st.session_state.knowledge_available:
        return

    try:
        knowledge_config = DifyKnowledgeConfig.from_env()
    except ValueError as exc:
        st.session_state.knowledge_available = False
        st.session_state.history_loaded = True
        logger.info("Knowledge features disabled (config missing): %s", exc)
        return

    st.session_state.knowledge_client = DifyKnowledgeClient(knowledge_config)


def _render_history() -> None:
    st.markdown('<div class="chat-scroll">', unsafe_allow_html=True)
    for message in st.session_state.get("messages", []):
        with st.chat_message(message.get("role", "user")):
            st.markdown(message.get("content", ""))
            if message.get("show_sources", True):
                _render_citations(
                    message.get("citations"),
                    fallback_to_web=message.get("fallback_to_web", False),
                )
    st.markdown("</div>", unsafe_allow_html=True)


def _render_citations(
    citations: Optional[List[Dict[str, str]]],
    fallback_to_web: bool = False,
) -> None:
    seen: Set[str] = set()
    ordered_sources: List[str] = []

    if citations:
        for citation in citations:
            source = citation.get("source") or ""
            title = citation.get("title") or ""

            source_stripped = source.strip()
            title_stripped = title.strip()

            if source_stripped and (
                source_stripped.lower().startswith(("http://", "https://"))
                or source_stripped.lower().endswith(".pdf")
            ):
                display_value = source_stripped
            elif title_stripped:
                display_value = title_stripped
            else:
                display_value = source_stripped or ""

            if not display_value:
                display_value = f"Source {len(ordered_sources) + 1}"

            if display_value in seen:
                continue
            seen.add(display_value)
            ordered_sources.append(display_value)

    # If no citations found and fallback is enabled, show "Web" as source
    if not ordered_sources and fallback_to_web:
        ordered_sources.append("Web")

    if not ordered_sources:
        return

    st.caption("Sources")
    for idx, display_value in enumerate(ordered_sources, start=1):
        st.markdown(f"{idx}. {display_value}")


def _append_message(
    role: str,
    content: str,
    conversation_id: Optional[str] = None,
    citations: Optional[List[Dict[str, str]]] = None,
    show_citations: bool = True,
    fallback_to_web: bool = False,
) -> None:
    message: Dict[str, Any] = {
        "role": role,
        "content": content,
        "show_sources": show_citations,
        "fallback_to_web": fallback_to_web,
    }
    if conversation_id:
        message["conversation_id"] = conversation_id
    if citations:
        message["citations"] = citations

    st.session_state.messages.append(message)

    if role == "user" and not st.session_state.knowledge_available:
        st.session_state.pending_hie_related = True
        return

    if not st.session_state.knowledge_available:
        return

    client: Optional[DifyKnowledgeClient] = st.session_state.get("knowledge_client")
    if not client:
        if role == "user":
            st.session_state.pending_hie_related = True
        return

    try:
        context_entry = client.store_message(
            email=st.session_state.user_email,
            role=role,
            content=content,
            conversation_id=conversation_id,
        )
        stored_name = client.get_known_name(st.session_state.user_email)
        if stored_name:
            st.session_state.user_name = stored_name
        if context_entry:
            st.session_state.context_history.append(context_entry)
            if role == "user":
                flag = (context_entry.get("question_hie_related") or "").strip().lower()
                st.session_state.pending_hie_related = flag == "yes" or flag == ""
        elif role == "user":
            st.session_state.pending_hie_related = True
    except DifyKnowledgeClientError:
        st.session_state.knowledge_available = False
        logger.exception("Disabling knowledge persistence due to error")
        if role == "user":
            st.session_state.pending_hie_related = True


def _load_history_from_knowledge() -> None:
    if (
        st.session_state.history_loaded
        or not st.session_state.user_email
        or not st.session_state.knowledge_available
    ):
        return

    client: Optional[DifyKnowledgeClient] = st.session_state.get("knowledge_client")
    if not client:
        return

    try:
        history = client.fetch_user_history(st.session_state.user_email)
    except DifyKnowledgeClientError:
        st.session_state.knowledge_available = False
        logger.exception("Disabling knowledge features due to fetch failure")
        st.session_state.history_loaded = True
        return

    st.session_state.context_history = history or []
    st.session_state.messages = []
    st.session_state.greeted = False

    if st.session_state.knowledge_client:
        stored_name = st.session_state.knowledge_client.get_known_name(
            st.session_state.user_email
        )
        if stored_name:
            st.session_state.user_name = stored_name

    st.session_state.history_loaded = True


def _sync_agent_conversation(agent: DifyAgent) -> None:
    for message in reversed(st.session_state.context_history + st.session_state.messages):
        conversation_id = message.get("conversation_id") or ""
        if conversation_id:
            agent.set_conversation_id(conversation_id)
            break


def _is_data_info_request(prompt: str) -> bool:
    """Check if user is asking about what data is being stored."""
    prompt_lower = prompt.lower().strip()
    info_keywords = [
        "what information",
        "what data",
        "what are you saving",
        "what do you save",
        "what are you storing",
        "what do you store",
        "what's being saved",
        "what is being saved",
        "what's being stored",
        "what is being stored",
        "show my data",
        "show my information",
        "view my data",
        "view my information",
        "my stored data",
        "my saved data",
    ]
    return any(keyword in prompt_lower for keyword in info_keywords)


def _is_delete_data_request(prompt: str) -> bool:
    """Check if user is requesting to delete their data."""
    prompt_lower = prompt.lower().strip()
    delete_keywords = [
        "delete my data",
        "delete my information",
        "remove my data",
        "remove my information",
        "erase my data",
        "erase my information",
        "clear my data",
        "clear my information",
        "forget me",
        "forget my data",
        "delete everything",
        "remove everything",
    ]
    return any(keyword in prompt_lower for keyword in delete_keywords)


def _handle_data_info_request() -> str:
    """Generate a response describing what data is stored for the user."""
    client: Optional[DifyKnowledgeClient] = st.session_state.get("knowledge_client")

    if not client or not st.session_state.knowledge_available:
        return (
            "I don't have any stored information about you because the data storage "
            "feature is not currently enabled."
        )

    try:
        info = client.get_stored_info_summary(st.session_state.user_email)
    except DifyKnowledgeClientError:
        return (
            "I'm sorry, I couldn't retrieve your stored information at this time. "
            "Please try again later."
        )

    if not info.get("has_data"):
        return (
            "I don't have any stored information about you yet. "
            "As we chat, I may save summaries of our conversations to help provide "
            "better support in the future."
        )

    response_parts = ["Here's what information I have stored about you:\n"]

    if info.get("name"):
        response_parts.append(f"- **Your name:** {info['name']}")

    response_parts.append(f"- **Number of stored messages:** {info['message_count']}")

    if info.get("first_interaction"):
        response_parts.append(f"- **First interaction:** {info['first_interaction']}")

    if info.get("last_interaction"):
        response_parts.append(f"- **Last interaction:** {info['last_interaction']}")

    if info.get("sample_topics"):
        response_parts.append("\n**Recent topics we discussed:**")
        for topic in info["sample_topics"]:
            # Truncate long summaries
            display_topic = topic[:100] + "..." if len(topic) > 100 else topic
            response_parts.append(f"- {display_topic}")

    response_parts.append(
        "\n*I store summarized versions of our conversations (not full transcripts) "
        "to provide more personalized support. If you'd like me to delete all your "
        "stored information, just say \"delete my data\".*"
    )

    return "\n".join(response_parts)


def _handle_delete_data_request() -> str:
    """Delete user data and return confirmation message."""
    client: Optional[DifyKnowledgeClient] = st.session_state.get("knowledge_client")

    if not client or not st.session_state.knowledge_available:
        return (
            "There's no stored data to delete because the data storage feature "
            "is not currently enabled."
        )

    try:
        deleted = client.delete_user_data(st.session_state.user_email)
    except DifyKnowledgeClientError:
        return (
            "I'm sorry, I couldn't delete your data at this time. "
            "Please try again later."
        )

    if deleted:
        # Clear local session state as well
        st.session_state.context_history = []
        st.session_state.user_name = ""
        return (
            "I've deleted all your stored information. Your conversation history "
            "and any personal details I had saved have been removed.\n\n"
            "Going forward, I may still save new conversations unless you ask me "
            "to delete them again. How can I help you today?"
        )
    else:
        return (
            "I don't have any stored information about you to delete. "
            "Your data is already clear!"
        )


def _get_recent_topics() -> List[str]:
    """Get list of recent topics discussed for radio button selection."""
    client: Optional[DifyKnowledgeClient] = st.session_state.get("knowledge_client")

    if not client or not st.session_state.knowledge_available:
        return []

    try:
        info = client.get_stored_info_summary(st.session_state.user_email)
    except DifyKnowledgeClientError:
        return []

    if not info.get("has_data"):
        return []

    return info.get("sample_topics", [])


def _load_appointments() -> List[Dict[str, Any]]:
    """Load appointments from knowledge base."""
    if st.session_state.appointments_loaded:
        return st.session_state.appointments_cache

    client: Optional[DifyKnowledgeClient] = st.session_state.get("knowledge_client")
    if not client or not st.session_state.knowledge_available:
        return []

    try:
        appointments = client.get_appointments(st.session_state.user_email)
        st.session_state.appointments_cache = appointments
        st.session_state.appointments_loaded = True
        return appointments
    except DifyKnowledgeClientError:
        return []


def _get_upcoming_reminders() -> List[Dict[str, Any]]:
    """Get appointments coming up within 3 days for reminders."""
    client: Optional[DifyKnowledgeClient] = st.session_state.get("knowledge_client")
    if not client or not st.session_state.knowledge_available:
        return []

    try:
        return client.get_upcoming_reminders(st.session_state.user_email, days=3)
    except DifyKnowledgeClientError:
        return []


def _add_appointment(
    appointment_type: str,
    appt_date: date,
    appt_time: str,
    doctor: str,
    location: str,
    notes: str,
) -> bool:
    """Add a new appointment. Returns True on success."""
    client: Optional[DifyKnowledgeClient] = st.session_state.get("knowledge_client")
    if not client or not st.session_state.knowledge_available:
        return False

    try:
        result = client.add_appointment(
            email=st.session_state.user_email,
            appointment_type=appointment_type,
            date=appt_date.strftime("%Y-%m-%d"),
            time=appt_time,
            doctor=doctor,
            location=location,
            notes=notes,
        )
        if result:
            # Refresh cache
            st.session_state.appointments_loaded = False
            return True
        return False
    except DifyKnowledgeClientError:
        return False


def _delete_appointment(appointment_id: str) -> bool:
    """Delete an appointment. Returns True on success."""
    client: Optional[DifyKnowledgeClient] = st.session_state.get("knowledge_client")
    if not client or not st.session_state.knowledge_available:
        return False

    try:
        result = client.delete_appointment(
            email=st.session_state.user_email,
            appointment_id=appointment_id,
        )
        if result:
            # Refresh cache
            st.session_state.appointments_loaded = False
        return result
    except DifyKnowledgeClientError:
        return False


def _format_appointment_date(date_str: str) -> str:
    """Format date string for display."""
    try:
        appt_date = datetime.strptime(date_str, "%Y-%m-%d").date()
        today = date.today()
        days_diff = (appt_date - today).days

        if days_diff == 0:
            return "Today"
        elif days_diff == 1:
            return "Tomorrow"
        elif days_diff < 7:
            return appt_date.strftime("%A")  # Day name
        else:
            return appt_date.strftime("%b %d, %Y")
    except ValueError:
        return date_str


def _is_preparation_acceptance(prompt: str) -> bool:
    """Check if user is accepting the appointment preparation offer."""
    prompt_lower = prompt.lower().strip()
    acceptance_phrases = [
        "yes",
        "yeah",
        "yep",
        "sure",
        "ok",
        "okay",
        "please",
        "yes please",
        "yes, please",
        "help me prepare",
        "help me",
        "i would like that",
        "that would be great",
        "that would be helpful",
        "sounds good",
        "go ahead",
        "definitely",
        "absolutely",
    ]
    return any(prompt_lower == phrase or prompt_lower.startswith(phrase + " ")
               for phrase in acceptance_phrases)


def _generate_personalized_questions(
    appointment_type: str,
    recent_topics: List[str],
    agent: "DifyAgent",
) -> str:
    """
    Use the LLM to generate personalized questions based on user's conversation history
    and the upcoming appointment type.
    """
    if not recent_topics:
        # No conversation history, return a simple message
        return (
            f"Since this is your first time using the assistant, I don't have specific "
            f"topics from our previous conversations to reference. However, for your "
            f"**{appointment_type}**, consider asking about your child's progress, "
            f"any concerns you've noticed, and what to expect going forward."
        )

    # Build a context string from recent topics
    topics_text = "\n".join(f"- {topic}" for topic in recent_topics[:5])

    # Create a prompt for the LLM to generate personalized questions
    prompt = f"""Based on the following topics this parent has discussed with me previously:

{topics_text}

They have an upcoming **{appointment_type}** appointment.

Please generate 3-4 personalized questions they should consider asking at this appointment. The questions should:
1. Be directly relevant to the {appointment_type}
2. Reference or follow up on the specific topics/concerns from their conversation history above
3. Be practical and actionable

Format your response as a bulleted list of questions only, without any introduction or conclusion."""

    try:
        response = agent.run(prompt)
        if response and response.answer:
            return response.answer
    except Exception as exc:
        logger.warning("Failed to generate personalized questions: %s", exc)

    # Fallback if LLM call fails
    return (
        f"Based on your previous conversations, consider asking about the topics "
        f"you've discussed with me, such as: {recent_topics[0][:100]}..."
    )


def _generate_preparation_message(
    appointment: Dict[str, Any],
    recent_topics: List[str],
    agent: "DifyAgent",
) -> str:
    """Generate a personalized preparation message for an appointment using LLM."""
    appt_type = appointment.get("appointment_type", "Other")
    appt_date = appointment.get("date", "")
    appt_time = appointment.get("time", "")
    doctor = appointment.get("doctor", "")
    location = appointment.get("location", "")

    # Format the date nicely
    formatted_date = _format_appointment_date(appt_date)

    # Build the preparation message
    parts = []

    # Intro
    parts.append(f"Here's how to prepare for your upcoming **{appt_type}**:")
    parts.append("")

    # Appointment details
    details = f"**Appointment Details:** {formatted_date} at {appt_time}"
    if doctor:
        details += f" with {doctor}"
    if location:
        details += f" at {location}"
    parts.append(details)
    parts.append("")

    # Generate personalized questions using LLM
    parts.append("**Questions to Consider Asking (Based on Your Previous Conversations):**")
    parts.append("")
    personalized_questions = _generate_personalized_questions(
        appointment_type=appt_type,
        recent_topics=recent_topics,
        agent=agent,
    )
    parts.append(personalized_questions)
    parts.append("")

    parts.append("*Is there anything specific about this appointment you'd like to discuss?*")

    return "\n".join(parts)


def _render_appointment_calendar(appointments: List[Dict[str, Any]]) -> None:
    """Render a calendar view of appointments with color coding and hover tooltips."""
    import calendar

    today = date.today()
    current_month = today.month
    current_year = today.year

    # Group appointments by date
    appt_by_date: Dict[str, List[Dict[str, Any]]] = {}
    for appt in appointments:
        appt_date = appt.get("date", "")
        if appt_date:
            if appt_date not in appt_by_date:
                appt_by_date[appt_date] = []
            appt_by_date[appt_date].append(appt)

    # Generate calendar HTML with hover tooltips
    cal = calendar.Calendar(firstweekday=6)  # Start week on Sunday

    # CSS for calendar styling
    calendar_css = """
    <style>
    .appt-calendar {
        width: 100%;
        border-collapse: collapse;
        font-size: 12px;
        margin-bottom: 10px;
    }
    .appt-calendar th {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        padding: 8px 4px;
        text-align: center;
        font-weight: 600;
        font-size: 11px;
    }
    .appt-calendar td {
        border: 1px solid #2d3748;
        padding: 4px;
        text-align: center;
        vertical-align: top;
        height: 45px;
        background: #1a1a2e;
        position: relative;
    }
    .appt-calendar td.other-month {
        background: #0d0d1a;
        color: #4a5568;
    }
    .appt-calendar td.today {
        background: #2d3748;
        border: 2px solid #667eea;
    }
    .appt-calendar .day-num {
        font-size: 11px;
        color: #a0aec0;
        margin-bottom: 2px;
    }
    .appt-calendar td.today .day-num {
        color: #667eea;
        font-weight: bold;
    }
    .appt-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
        display: inline-block;
        margin: 1px;
        cursor: pointer;
        position: relative;
    }
    .appt-dot:hover .appt-tooltip {
        display: block;
    }
    .appt-tooltip {
        display: none;
        position: absolute;
        bottom: 100%;
        left: 50%;
        transform: translateX(-50%);
        background: #1a1a2e;
        border: 1px solid #667eea;
        border-radius: 8px;
        padding: 8px 12px;
        min-width: 180px;
        z-index: 1000;
        box-shadow: 0 4px 12px rgba(0,0,0,0.4);
        text-align: left;
        margin-bottom: 5px;
    }
    .appt-tooltip::after {
        content: '';
        position: absolute;
        top: 100%;
        left: 50%;
        margin-left: -5px;
        border-width: 5px;
        border-style: solid;
        border-color: #667eea transparent transparent transparent;
    }
    .appt-tooltip-title {
        font-weight: 600;
        color: #fff;
        font-size: 12px;
        margin-bottom: 4px;
    }
    .appt-tooltip-time {
        color: #a0aec0;
        font-size: 11px;
    }
    .appt-tooltip-detail {
        color: #718096;
        font-size: 10px;
        margin-top: 2px;
    }
    .calendar-month-nav {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 10px;
        padding: 0 5px;
    }
    .calendar-month-title {
        font-weight: 600;
        color: #e2e8f0;
        font-size: 14px;
    }
    .calendar-legend {
        display: flex;
        flex-wrap: wrap;
        gap: 6px;
        margin-top: 10px;
        padding: 8px;
        background: #1a1a2e;
        border-radius: 8px;
        font-size: 10px;
    }
    .legend-item {
        display: flex;
        align-items: center;
        gap: 4px;
    }
    .legend-dot {
        width: 8px;
        height: 8px;
        border-radius: 50%;
    }
    .legend-text {
        color: #a0aec0;
    }
    </style>
    """

    # Determine which months to show (current and next if appointments span)
    months_to_show = [(current_year, current_month)]

    # Check if we need to show next month
    next_month = current_month + 1
    next_year = current_year
    if next_month > 12:
        next_month = 1
        next_year += 1

    for appt_date_str in appt_by_date.keys():
        try:
            appt_date = datetime.strptime(appt_date_str, "%Y-%m-%d").date()
            if (appt_date.year, appt_date.month) == (next_year, next_month):
                if (next_year, next_month) not in months_to_show:
                    months_to_show.append((next_year, next_month))
                break
        except ValueError:
            continue

    html_content = calendar_css

    for year, month in months_to_show:
        month_name = calendar.month_name[month]
        html_content += f'<div class="calendar-month-title">{month_name} {year}</div>'
        html_content += '<table class="appt-calendar">'

        # Header row with day names
        html_content += "<tr>"
        for day_name in ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"]:
            html_content += f"<th>{day_name}</th>"
        html_content += "</tr>"

        # Calendar weeks
        month_days = cal.monthdatescalendar(year, month)
        for week in month_days:
            html_content += "<tr>"
            for day in week:
                is_other_month = day.month != month
                is_today = day == today
                date_str = day.strftime("%Y-%m-%d")

                cell_class = ""
                if is_other_month:
                    cell_class = "other-month"
                elif is_today:
                    cell_class = "today"

                html_content += f'<td class="{cell_class}">'
                html_content += f'<div class="day-num">{day.day}</div>'

                # Add appointment dots
                if date_str in appt_by_date and not is_other_month:
                    html_content += '<div style="display:flex;flex-wrap:wrap;justify-content:center;gap:2px;">'
                    for appt in appt_by_date[date_str]:
                        appt_type = appt.get("appointment_type", "Other")
                        color = APPOINTMENT_COLORS.get(appt_type, "#607D8B")
                        appt_time = appt.get("time", "")
                        doctor = appt.get("doctor", "")
                        location = appt.get("location", "")

                        tooltip_html = f'<div class="appt-tooltip">'
                        tooltip_html += f'<div class="appt-tooltip-title">{appt_type}</div>'
                        tooltip_html += f'<div class="appt-tooltip-time">{appt_time}</div>'
                        if doctor:
                            tooltip_html += f'<div class="appt-tooltip-detail">With: {doctor}</div>'
                        if location:
                            tooltip_html += f'<div class="appt-tooltip-detail">At: {location}</div>'
                        tooltip_html += '</div>'

                        html_content += f'<span class="appt-dot" style="background-color:{color};">{tooltip_html}</span>'
                    html_content += '</div>'

                html_content += "</td>"
            html_content += "</tr>"

        html_content += "</table>"

    # Add legend
    html_content += '<div class="calendar-legend">'
    # Only show legend for appointment types that have appointments
    used_types = set()
    for appts in appt_by_date.values():
        for appt in appts:
            used_types.add(appt.get("appointment_type", "Other"))

    for appt_type in APPOINTMENT_TYPES:
        if appt_type in used_types:
            color = APPOINTMENT_COLORS.get(appt_type, "#607D8B")
            short_name = appt_type.split()[0]  # First word only for legend
            html_content += f'<div class="legend-item"><span class="legend-dot" style="background-color:{color};"></span><span class="legend-text">{short_name}</span></div>'

    html_content += '</div>'

    st.markdown(html_content, unsafe_allow_html=True)


def _render_persona_selection() -> None:
    st.markdown(
        """
        <div class="landing-header">
            <h1 class="landing-title">Welcome to HIE Support Agent</h1>
            <p class="landing-subtitle">Personalized AI-Powered Support for Parents</p>
            <p class="landing-description">
                Choose the persona that best matches your current journey. Our AI assistant is designed to provide
                tailored guidance and support based on your specific stage and needs.
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2, gap="large")

    personas = {
        "sarah": {
            "avatar": "👩",
            "name": "Sarah",
            "stage": "NICU Stage Parent",
            "subtitle": "Information seeking to learn more about HIE",
            "description": "Sarah is a 32-year-old parent whose baby, Emma (born October 22, 2025), was diagnosed with Hypoxic-Ischemic Encephalopathy (HIE) shortly after birth three weeks ago. Emma is currently 3 weeks old. Seeking support and information, Sarah has been using an AI Large Language Model (LLM) chatbot designed specifically for parents of children with HIE. Over the past three weeks, Sarah has asked the chatbot ten questions about her baby's condition, treatments, and developmental milestones. Sarah has a follow-up appointment coming up soon with her baby's neonatologist.",
        },
        "marcus": {
            "avatar": "👨",
            "name": "Marcus",
            "stage": "Early Intervention Stage Parent",
            "subtitle": "Focused more on learning and attention",
            "description": "Marcus is a 38-year-old parent whose daughter, Zara (born September 10, 2021), was diagnosed with Hypoxic-Ischemic Encephalopathy (HIE) shortly after birth four years ago. Zara is now 4 years, 2 months old and receives multiple early intervention services including physical therapy, occupational therapy, and speech therapy. She has been diagnosed with spastic cerebral palsy and has expressive language delays. Seeking ongoing support and information, Marcus has been using an AI Large Language Model (LLM) chatbot designed specifically for parents of children with HIE. Over the past three months, Marcus has asked the chatbot ten questions about his daughter's therapies, development, and educational planning. Marcus has an upcoming IEP meeting to discuss Zara's transition from preschool special education to kindergarten.",
        }
    }

    with col1:
        persona = personas["sarah"]
        selected_class = "selected" if st.session_state.selected_persona == "sarah" else ""

        st.markdown(f"""
        <div class="persona-card {selected_class}">
            <div class="persona-avatar">{persona['avatar']}</div>
            <div class="persona-title">{persona['name']}</div>
            <div class="persona-subtitle">{persona['stage']}</div>
            <div class="persona-details">
                <p>{persona['description']}</p>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Continue as Sarah", key="btn_sarah", use_container_width=True):
            st.session_state.selected_persona = "sarah"
            st.rerun()

    with col2:
        persona = personas["marcus"]
        selected_class = "selected" if st.session_state.selected_persona == "marcus" else ""

        st.markdown(f"""
        <div class="persona-card {selected_class}">
            <div class="persona-avatar">{persona['avatar']}</div>
            <div class="persona-title">{persona['name']}</div>
            <div class="persona-subtitle">{persona['stage']}</div>
            <div class="persona-details">
                <p>{persona['description']}</p>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if st.button("Continue as Marcus", key="btn_marcus", use_container_width=True):
            st.session_state.selected_persona = "marcus"
            st.rerun()

    # Footer
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(
        """
        <div style="text-align: center; padding: 2rem 0 1rem 0; color: #94a3b8; font-size: 0.9rem;">
            <p style="margin: 0;">🧠 Powered by Dify AI & Dr. T. Tsai & G. Nandy Research Lab</p>
            <p style="margin: 0.5rem 0 0 0; font-size: 0.85rem; color: #cbd5e1;">
                Advanced AI technology for personalized HIE parent support
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )


def main() -> None:
    st.set_page_config(
        page_title="HIE Support Agent - Personalized AI Assistance",
        page_icon="🧠",
        layout="wide",
        initial_sidebar_state="expanded",
    )

    # Hide Streamlit default elements for cleaner look (keep header for sidebar toggle)
    st.markdown(
        """
        <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        .block-container {
            padding-top: 2rem;
            padding-bottom: 2rem;
        }
        </style>
        """,
        unsafe_allow_html=True
    )

    _ensure_session_state()
    _inject_chat_styles()

    # Step 1: Persona Selection
    if not st.session_state.selected_persona:
        _render_persona_selection()
        return

    # Step 2: Email Authentication
    if not st.session_state.user_email:
        # Show selected persona info
        persona_name = st.session_state.selected_persona.capitalize()
        persona_emoji = "👩" if st.session_state.selected_persona == "sarah" else "👨"
        persona_stage = "NICU Stage Parent" if st.session_state.selected_persona == "sarah" else "Early Intervention Stage Parent"

        st.markdown(
            f"""
            <div class="landing-header">
                <h1 class="landing-title">Almost There!</h1>
                <p class="landing-subtitle">{persona_emoji} Continuing as {persona_name} - {persona_stage}</p>
                <p class="landing-description">
                    Please enter your email address to access your personalized support experience.
                    Your information is secure and private.
                </p>
            </div>
            """,
            unsafe_allow_html=True
        )

        # Center the form
        col_left, col_center, col_right = st.columns([1, 2, 1])

        with col_center:
            email = st.text_input("Email address", placeholder="name@example.com", label_visibility="collapsed")
            error_message = ""

            col1, col2 = st.columns([3, 1])
            with col1:
                if st.button("Continue to Chat", use_container_width=True):
                    candidate = email.strip()
                    if (
                        "@" not in candidate
                        or candidate.count("@") != 1
                        or candidate.startswith("@")
                        or candidate.endswith("@")
                    ):
                        error_message = "Please enter a valid email address."
                    else:
                        st.session_state.user_email = candidate
                        st.rerun()

            with col2:
                if st.button("← Back", use_container_width=True):
                    st.session_state.selected_persona = None
                    st.rerun()

            if error_message:
                st.error(error_message)

        return

    _ensure_knowledge_client()
    _load_history_from_knowledge()

    agent = _bootstrap_agent()
    _sync_agent_conversation(agent)

    # Show consent message for new users or greeting for returning users
    should_greet = (
        st.session_state.history_loaded
        and bool(st.session_state.context_history)
        and not st.session_state.greeted
    )

    should_show_consent = (
        st.session_state.history_loaded
        and not st.session_state.context_history
        and not st.session_state.consent_shown
    )

    if should_greet:
        greeting = (
            f"Hello {st.session_state.user_name}, Nice to talk to you again. "
            "How can I help you this time?"
            if st.session_state.user_name
            else "Hello there, how can I help you today?"
        )

        # Check for upcoming appointment reminders
        upcoming_reminders = _get_upcoming_reminders()
        appointment_section = ""
        if upcoming_reminders:
            # Get the soonest appointment for preparation offer
            soonest_appt = upcoming_reminders[0]
            days_until = soonest_appt.get("days_until", 0)
            appt_type = soonest_appt.get("appointment_type", "Appointment")
            appt_date = soonest_appt.get("date", "")
            appt_time = soonest_appt.get("time", "")

            # Format the appointment time description
            if days_until == 0:
                time_desc = f"today at {appt_time}"
            elif days_until == 1:
                time_desc = f"tomorrow at {appt_time}"
            else:
                formatted = _format_appointment_date(appt_date)
                time_desc = f"on {formatted} at {appt_time}"

            # Store the appointment for preparation if user accepts
            st.session_state.preparation_appointment = soonest_appt
            st.session_state.preparation_offer_shown = True

            # Build the preparation offer message
            appointment_section = (
                f"\n\nI see that you have an upcoming **{appt_type}** appointment {time_desc}. "
                "Would you like me to help you prepare for it?"
            )

            # If there are more appointments, mention them too
            if len(upcoming_reminders) > 1:
                other_count = len(upcoming_reminders) - 1
                appointment_section += f"\n\n*(You also have {other_count} other upcoming appointment{'s' if other_count > 1 else ''} scheduled.)*"

        consent_reminder = (
            "\n\n*To serve you better, I may save some of our chat. "
            "But you have the choice to delete or remove saved information at any time. "
            "Just ask me \"what information are you saving?\" or \"delete my data\" anytime.*"
        )
        st.session_state.messages = [
            {"role": "assistant", "content": greeting + appointment_section + consent_reminder, "show_sources": False}
        ] + st.session_state.messages
        st.session_state.greeted = True
        st.session_state.consent_shown = True
    elif should_show_consent:
        consent_message = (
            "Hello! Welcome to the HIE Support Agent. I'm here to help you.\n\n"
            "*To serve you better, I may save some of our chat. "
            "But you have the choice to delete or remove saved information at any time. "
            "Just ask me \"what information are you saving?\" or \"delete my data\" anytime.*\n\n"
            "How can I assist you today?"
        )
        st.session_state.messages = [
            {"role": "assistant", "content": consent_message, "show_sources": False}
        ] + st.session_state.messages
        st.session_state.consent_shown = True

    # Sidebar with data privacy controls
    with st.sidebar:
        st.markdown("### Data Privacy")
        st.markdown(
            "*I may save summaries of our chats to serve you better. "
            "You can manage your data anytime.*"
        )

        col1, col2 = st.columns(2)
        with col1:
            if st.button("View My Data", use_container_width=True):
                st.session_state._show_data_info = True
        with col2:
            if st.button("Delete My Data", use_container_width=True):
                st.session_state._confirm_delete = True

        # Handle View Data modal
        if st.session_state.get("_show_data_info"):
            st.divider()
            st.markdown("#### Your Stored Information")
            info_response = _handle_data_info_request()
            st.markdown(info_response)
            if st.button("Close", key="close_info"):
                st.session_state._show_data_info = False
                st.rerun()

        # Handle Delete confirmation
        if st.session_state.get("_confirm_delete"):
            st.divider()
            st.warning("Are you sure you want to delete all your stored data? This cannot be undone.")
            col_yes, col_no = st.columns(2)
            with col_yes:
                if st.button("Yes, Delete", type="primary", use_container_width=True):
                    delete_response = _handle_delete_data_request()
                    st.session_state._confirm_delete = False
                    st.session_state._delete_result = delete_response
                    st.rerun()
            with col_no:
                if st.button("Cancel", use_container_width=True):
                    st.session_state._confirm_delete = False
                    st.rerun()

        # Show delete result
        if st.session_state.get("_delete_result"):
            st.divider()
            st.success(st.session_state._delete_result)
            if st.button("OK", key="close_delete"):
                st.session_state._delete_result = None
                st.rerun()

        st.divider()

        # Recent Topics Section with Radio Buttons
        recent_topics = _get_recent_topics()
        if recent_topics:
            st.markdown("### Recent Topics Discussed")
            st.markdown("*Select a topic to ask more about it:*")

            # Create radio button options with truncated display
            topic_options = ["None"] + [
                (topic[:80] + "...") if len(topic) > 80 else topic
                for topic in recent_topics
            ]

            selected_index = st.radio(
                "Select a topic:",
                options=range(len(topic_options)),
                format_func=lambda i: topic_options[i],
                key="topic_radio",
                label_visibility="collapsed",
            )

            if selected_index > 0:
                # User selected a topic (not "None")
                selected_topic = recent_topics[selected_index - 1]
                if st.button("Ask about this topic", use_container_width=True):
                    st.session_state.selected_topic = f"Tell me more about: {selected_topic}"
                    st.rerun()

        st.divider()

        # Appointments Section
        st.markdown("### My Appointments")

        # Load appointments
        appointments = _load_appointments()

        # Add Appointment button
        if st.button("+ Add Appointment", use_container_width=True):
            st.session_state.show_appointment_form = True

        # Show appointment form
        if st.session_state.show_appointment_form:
            st.divider()
            st.markdown("#### New Appointment")

            appt_type = st.selectbox(
                "Appointment Type",
                options=APPOINTMENT_TYPES,
                key="appt_type_select",
            )

            appt_date = st.date_input(
                "Date",
                min_value=date.today(),
                value=date.today() + timedelta(days=1),
                key="appt_date_input",
            )

            appt_time = st.time_input(
                "Time",
                value=datetime.strptime("09:00", "%H:%M").time(),
                key="appt_time_input",
            )

            appt_doctor = st.text_input(
                "Doctor/Provider (optional)",
                key="appt_doctor_input",
            )

            appt_location = st.text_input(
                "Location (optional)",
                key="appt_location_input",
            )

            appt_notes = st.text_area(
                "Notes (optional)",
                key="appt_notes_input",
                height=68,
            )

            col_save, col_cancel = st.columns(2)
            with col_save:
                if st.button("Save", type="primary", use_container_width=True):
                    time_str = appt_time.strftime("%H:%M")
                    success = _add_appointment(
                        appointment_type=appt_type,
                        appt_date=appt_date,
                        appt_time=time_str,
                        doctor=appt_doctor,
                        location=appt_location,
                        notes=appt_notes,
                    )
                    if success:
                        st.session_state.show_appointment_form = False
                        st.session_state._appt_success = "Appointment added!"
                        st.rerun()
                    else:
                        st.error("Failed to add appointment. Max limit may be reached.")

            with col_cancel:
                if st.button("Cancel", use_container_width=True, key="cancel_appt"):
                    st.session_state.show_appointment_form = False
                    st.rerun()

        # Show success message
        if st.session_state.get("_appt_success"):
            st.success(st.session_state._appt_success)
            st.session_state._appt_success = None

        # Show calendar view of appointments
        if appointments:
            st.divider()
            _render_appointment_calendar(appointments)

            # Expander for managing appointments (delete)
            with st.expander("Manage Appointments"):
                for appt in appointments:
                    appt_id = appt.get("id", "")
                    appt_type = appt.get("appointment_type", "Appointment")
                    appt_date_str = appt.get("date", "")
                    appt_time = appt.get("time", "")
                    color = APPOINTMENT_COLORS.get(appt_type, "#607D8B")

                    formatted_date = _format_appointment_date(appt_date_str)

                    col_info, col_del = st.columns([3, 1])
                    with col_info:
                        st.markdown(
                            f'<span style="display:inline-block;width:10px;height:10px;'
                            f'border-radius:50%;background-color:{color};margin-right:8px;"></span>'
                            f'**{appt_type}**<br/>'
                            f'<span style="color:#a0aec0;font-size:12px;">{formatted_date} at {appt_time}</span>',
                            unsafe_allow_html=True
                        )
                    with col_del:
                        if st.button("X", key=f"del_appt_{appt_id}", help="Delete"):
                            if _delete_appointment(appt_id):
                                st.rerun()
                            else:
                                st.error("Failed to delete.")
                    st.markdown("---")
        elif not st.session_state.show_appointment_form:
            st.caption("No upcoming appointments.")

        st.divider()

    header_container = st.container()
    history_container = st.container()

    with header_container:
        # Display user info
        st.markdown(f"**Logged in as:** {st.session_state.user_email}")
        if st.session_state.user_name:
            st.markdown(f"**Name on record:** {st.session_state.user_name}")
        st.divider()

    with history_container:
        _render_history()

    # Check if a topic was selected from the sidebar
    prompt = None
    if st.session_state.selected_topic:
        prompt = st.session_state.selected_topic
        st.session_state.selected_topic = None  # Clear after use

    # Show chat input - if topic was selected, still show the input for user to see
    user_input = st.chat_input("Ask something...")
    if user_input:
        prompt = user_input

    if not prompt:
        return

    with st.chat_message("user"):
        st.markdown(prompt)

    # Check for data privacy commands first
    is_data_request = _is_data_info_request(prompt)
    is_delete_request = _is_delete_data_request(prompt)

    if is_data_request or is_delete_request:
        # Handle data privacy requests locally without calling the agent
        st.session_state.messages.append({
            "role": "user",
            "content": prompt,
            "show_sources": False,
        })

        if is_delete_request:
            response_content = _handle_delete_data_request()
        else:
            response_content = _handle_data_info_request()

        with st.chat_message("assistant"):
            st.markdown(response_content)

        st.session_state.messages.append({
            "role": "assistant",
            "content": response_content,
            "show_sources": False,
        })

        st.rerun()
        return

    # Check for appointment preparation acceptance
    if (
        st.session_state.preparation_offer_shown
        and st.session_state.preparation_appointment is not None
        and _is_preparation_acceptance(prompt)
    ):
        # User accepted the preparation offer
        st.session_state.messages.append({
            "role": "user",
            "content": prompt,
            "show_sources": False,
        })

        # Get recent topics for personalization
        recent_topics = _get_recent_topics()

        # Generate the preparation message (uses LLM, so show spinner)
        with st.spinner("Preparing personalized questions based on your conversation history..."):
            preparation_response = _generate_preparation_message(
                appointment=st.session_state.preparation_appointment,
                recent_topics=recent_topics,
                agent=agent,
            )

        with st.chat_message("assistant"):
            st.markdown(preparation_response)

        st.session_state.messages.append({
            "role": "assistant",
            "content": preparation_response,
            "show_sources": False,
        })

        # Clear the preparation state so the offer isn't repeated
        st.session_state.preparation_appointment = None

        st.rerun()
        return

    current_conversation_id = agent.conversation_id
    _append_message("user", prompt, current_conversation_id)
    should_show_sources = st.session_state.get("pending_hie_related", True)

    try:
        with st.spinner("Thinking..."):
            agent_response = agent.run(prompt)
    except Exception as exc:  # pragma: no cover - surface to UI
        logger.exception("Streamlit chat exchange failed")
        agent_response = AgentResponse(
            answer=f"[error] Unable to fetch response: {exc}",
            conversation_id=agent.conversation_id,
            citations=[],
            metadata={},
        )

    with st.chat_message("assistant"):
        st.markdown(agent_response.answer or "_No response returned._")
        # Only show sources if the question was HIE/medical related
        # Default to showing sources (True) to be safe
        if should_show_sources:
            _render_citations(agent_response.citations, fallback_to_web=False)

    _append_message(
        "assistant",
        agent_response.answer,
        agent.conversation_id,
        citations=agent_response.citations,
        show_citations=should_show_sources,
        fallback_to_web=False,
    )

    st.rerun()


if __name__ == "__main__":
    main()
