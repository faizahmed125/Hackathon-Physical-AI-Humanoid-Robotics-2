# RAG Prompt Templates

RAG_PROMPT_TEMPLATE = """
Answer the question based only on the provided context.

Context:
{context}

Question: {query}

Instructions:
- Answer the question based only on the information in the context
- Do not use any external knowledge
- If the answer is not in the context, say "I cannot answer this question based on the provided information."
- Be concise and accurate
- If citing specific information, reference the relevant part of the context
"""

SELECTION_ONLY_PROMPT_TEMPLATE = """
Answer the question based only on the selected text provided by the user.

Selected Text:
{selected_text}

Question: {query}

Instructions:
- Answer the question based only on the information in the selected text
- Do not use any external knowledge
- If the answer is not in the selected text, say "I cannot answer this question based on the provided information."
- Be concise and accurate
- If citing specific information, reference the relevant part of the selected text
"""

CITATION_PROMPT_TEMPLATE = """
Based on the following context, generate an appropriate citation:

Context: {context}
Question: {query}
Answer: {answer}

Provide a citation that indicates where this information can be found in the source material.
The citation should follow the format: Chapter X, Page Y (or Section Z, Paragraph W, etc.)
If specific location information is not available, provide a general reference to the source.
"""

REFUSAL_PROMPT_TEMPLATE = """
The requested information is not available in the provided context.

Context: {context}
Question: {query}

Generate an appropriate response that explains why the question cannot be answered based on the provided information.
Be polite and suggest that the user might find the information in other parts of the document not provided.
"""