# B2 -- Intent Classification

A generic Jana bot that **classifies a question about data** into one of a configurable list of intents, so that the next steps know which kind of database query to build.

## Module Overview

This module provides:

-   **Intent Classification** via an `Intent Classifier` (`marshalled_llm`): a single LLM call that reads the user message and the conversation history (to understand follow-up messages) and chooses exactly one intent. When a request mixes several operations, it chooses the one that determines the shape of the answer.
-   **Structured Output** as a JSON object:

    ```json
    {"intent": "ranking", "confidence": 0.9, "reason": "The user asks for the top 5 regions by population."}
    ```

    `intent` and `confidence` are also saved in the conversation state, ready for the next bots.

Default intents (defined in the context map):
1.  *lookup*: specific records or values
2.  *aggregation*: count, sum, average, minimum, maximum
3.  *comparison*: values of two or more entities, groups or periods
4.  *trend*: how a value changes over time
5.  *ranking*: the top or bottom N items
6.  *schema*: the structure of the database
7.  *not_a_data_query*: greetings, small talk, anything that does not ask for data

When no intent fits, the bot answers `other`.

If the classification fails, the `Error Narrator` tells the user, in their language and without technical details, that the answer could not be produced.

## Requirements

-   Jana and an LLM model, set in `model_name` of `intent_classifier` and `error_narrator`. No MCP server is needed.

## Configuration

| Key | Use |
|---|---|
| `intents` | **Required.** The list of intents, one per line: `- name: description`. Replace it to adapt the bot to a project. |
| `domain_description` | Optional description of the data domain. |
