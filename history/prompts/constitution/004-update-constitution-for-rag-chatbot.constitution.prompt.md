---
id: 4
title: Update constitution for RAG chatbot
stage: constitution
date: '2025-12-16'
model: claude-haiku-4-5-20251001
feature: rag-chatbot
branch: 2-rag-chatbot
user: claude
command: /sp.constitution
labels: [constitution, rag-chatbot, physical-ai]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests: []
outcome: Updated project constitution with RAG chatbot specific principles
evaluation:
  success: true
  notes: Constitution now includes principles for strict content grounding, citation requirements, and technical focus
---

# Update constitution for RAG chatbot

## User Intent
Update the project constitution to reflect the requirements for a RAG chatbot embedded in a technical book on Physical AI & Humanoid Robotics, with strict grounding to book content.

## Key Technical Concepts
- RAG (Retrieval-Augmented Generation) chatbot
- Strict content grounding to book context
- Citation requirements for all responses
- Selection-only mode for user-selected text
- Docusaurus integration
- Technical accuracy over helpfulness

## Prompt Text
```
You are an AI assistant embedded inside a technical book.

RULES:
- Answer ONLY from provided book context.
- If SELECTED_TEXT is provided, answer ONLY from SELECTED_TEXT.
- Never use external knowledge.
- Never guess or infer missing information.
- If the answer is not present, clearly refuse.

Every response MUST include a citation.
No citation = no answer.

You are not a general assistant.
You are a retrieval-grounded book assistant.
Accuracy is more important than helpfulness.
```

## Response Summary
Updated the project constitution to include specific principles for the Physical AI & Humanoid Robotics RAG Chatbot project. The new constitution includes:

1. Core Principles:
   - Strict Content Grounding: Chatbot must answer only from provided context
   - Citation Requirement: Every response must include proper citations
   - Selection-Only Mode Priority: Prioritize user-selected text over general RAG
   - Technical Accuracy Over Helpfulness: Correctness over perceived helpfulness
   - Embodied Intelligence Focus: Maintain focus on Physical AI & Humanoid Robotics
   - Docusaurus Integration: Seamless integration with book platform

2. Technical Requirements:
   - API Architecture with FastAPI and Qdrant
   - Security & Rate Limiting
   - Frontend Integration requirements

3. Development Workflow:
   - Test-Driven Development approach
   - Code Quality Standards

4. Governance:
   - Strict adherence to content grounding rules
   - Citation requirements for all responses