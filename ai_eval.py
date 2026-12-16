import re
from groq import Groq


def evaluate_answer(client_key, question, answer, role):
    """Provides a deep-dive critique of the candidate's response."""
    if not client_key:
        words = len((answer or "").split())
        fallback_score = min(9, max(4, words // 12 + 4))
        return (
            f"### 🎯 Technical Score: {fallback_score}/10\n\n"
            "### 📝 Content Analysis\n"
            f"Recorded a {words}-word response for **{role}**.\n\n"
            "### 💡 Tip\n"
            "Configure `GROQ_API_KEY` to unlock full AI technical scoring and model answers."
        )

    client = Groq(api_key=client_key)

    prompt = f"""
    You are Interview Sarthi, an Elite Technical Interviewer. Evaluate the candidate's response for a {role} role.

    Question: {question}
    Answer: {answer}

    Provide your evaluation in strict Markdown with these sections:
    ### 🎯 Technical Score: [X/10]

    ### 📝 Content Analysis
    Check for technical accuracy, use of keywords, and logical flow.

    ### 🗣️ Communication Feedback
    Analyze clarity and professional tone.

    ### 💡 Areas of Improvement
    Identify missing concepts or weak points.

    ### 🌟 Model Answer
    Provide a concise example of a high-quality response.
    """

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are Interview Sarthi, a professional technical career coach."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.4,
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"### 🎯 Technical Score: 6/10\n\nAI Critique currently unavailable: {str(e)}"


def extract_score_from_eval(eval_text: str, default: float = 7.5) -> float:
    """Parses numeric X/10 score from AI evaluation markdown."""
    if not eval_text:
        return default
    match = re.search(r"(\d+(?:\.\d+)?)\s*/\s*10", eval_text)
    if match:
        try:
            val = float(match.group(1))
            return max(0.0, min(10.0, val))
        except ValueError:
            return default
    return default
