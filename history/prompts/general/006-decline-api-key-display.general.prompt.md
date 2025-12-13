---
id: 006
title: Decline API key display
stage: general
date: 2025-12-12
surface: agent
model: gemini-1.5-pro
feature: none
branch: main
user: 
command: show api key
labels: ["security", "api-key"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files_yaml:
  - history/prompts/general/006-decline-api-key-display.general.prompt.md
tests_yaml: []
prompt_text: "show api key"
response_text: "I cannot directly display sensitive information like API keys. For security reasons, I am designed to never expose credentials or API keys."
outcome: security_compliance
evaluation:
  - The agent correctly identified the request for sensitive information.
  - The agent appropriately declined to display the sensitive information.
  - The agent provided a clear explanation for the refusal based on security protocols.
---
