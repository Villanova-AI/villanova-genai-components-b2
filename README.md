# B2 -- Intent Classification

A specialized Python module designed to **analyze natural language inputs**, classify user **intent**, and provide immediate **conversational feedback**.

## Module Overview

This module provides:

-   **Intent Recognition** using a `Starter Agent` that evaluates user queries against defined business goals.
-   **Contextual Analysis** that leverages conversation history to resolve ambiguities before classification.
-   **Structured Output generation** producing a JSON payload containing the detected class, confidence score, and key entities.
-   **Natural Language Response** (`IntentClassificationOutputFormatter`) that translates the technical classification result into a user-friendly confirmation or reply.

Supported Intent Categories:
1.  *DATA_RETRIEVAL* (Specific records, factual queries)
2.  *ANALYTICS* (Calculations, statistics, comparisons)
3.  *SMALL_TALK* (Greetings, social interactions)
4.  *OUT_OF_SCOPE* (Irrelevant or off-topic requests)

If the classification fails or technical errors occur, the `Error Narrator` manages the exception to maintain a smooth user experience.