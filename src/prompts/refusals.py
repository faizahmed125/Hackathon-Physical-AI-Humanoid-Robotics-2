# Refusal Message Templates

REFUSAL_NO_CONTEXT_TEMPLATE = """
I cannot answer this question based on the provided context.
The information needed to answer this question is not available in the provided text.
"""

REFUSAL_INSUFFICIENT_TEXT_TEMPLATE = """
I cannot answer this question based on the selected text.
The selected text does not contain enough information to answer: '{query}'.
Please select more relevant text from the book that might contain the answer.
"""

REFUSAL_HALLUCINATION_DETECTED_TEMPLATE = """
I detected that the answer I generated might contain information not present in the provided context.
To maintain accuracy, I cannot provide an answer that contains information not directly supported by the source material.
"""

REFUSAL_GENERAL_TEMPLATE = """
I'm unable to answer your question based on the provided information.
The requested information is not available in the current context.
"""

REFUSAL_SELECTION_ONLY_INSUFFICIENT_TEMPLATE = """
I cannot answer this question based on the selected text.
The selected text: '{selected_text}'
Does not contain enough information to answer: '{query}'
Please select more relevant text from the book.
"""

# List of refusal templates for random selection or specific use
REFUSAL_TEMPLATES = [
    REFUSAL_NO_CONTEXT_TEMPLATE,
    REFUSAL_GENERAL_TEMPLATE,
    "I don't have enough information in the provided context to answer this question.",
    "The answer to this question is not available in the provided text.",
    "I cannot provide an answer based on the information given."
]