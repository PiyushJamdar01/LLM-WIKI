
"""Shared LLM invocation, token tracking, and JSON parsing helpers."""

import json
import re

from langchain_core.messages import HumanMessage, SystemMessage
from langfuse import get_client

from llm import llm


def call_llm(
    system_prompt,
    user_prompt,
    operation="wiki-llm-call",
    metadata=None,
):
    """Call the LLM and record its token usage in Langfuse."""

    langfuse = get_client()

    with langfuse.start_as_current_observation(
        as_type="generation",
        name=operation,
        model=llm.model_name,
        input=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        metadata=metadata or {},
    ) as generation:

        response = llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt),
        ])

        content = response.content

        if not isinstance(content, str):
            raise ValueError("The LLM returned a non-text response.")

        content = content.strip()

        if not content:
            raise ValueError("The LLM returned an empty response.")

        # First try LangChain's standard usage metadata.
        usage = getattr(response, "usage_metadata", None) or {}

        input_tokens = usage.get("input_tokens")
        output_tokens = usage.get("output_tokens")
        total_tokens = usage.get("total_tokens")

        # Fall back to OpenAI-compatible response metadata.
        if input_tokens is None or output_tokens is None:
            response_metadata = (
                getattr(response, "response_metadata", {}) or {}
            )
            token_usage = response_metadata.get("token_usage", {}) or {}

            if input_tokens is None:
                input_tokens = token_usage.get("prompt_tokens")

            if output_tokens is None:
                output_tokens = token_usage.get("completion_tokens")

            if total_tokens is None:
                total_tokens = token_usage.get("total_tokens")

        usage_details = {}

        if input_tokens is not None:
            usage_details["input"] = input_tokens

        if output_tokens is not None:
            usage_details["output"] = output_tokens

        if total_tokens is not None:
            usage_details["total"] = total_tokens

        generation.update(
            output=content,
            usage_details=usage_details or None,
        )

        print(
            f"[TOKEN USAGE] {operation}: "
            f"input={input_tokens}, "
            f"output={output_tokens}, "
            f"total={total_tokens}"
        )

        return content


def parse_llm_json(raw, description):
    """Parse a JSON object returned by the LLM."""

    raw = raw.strip()

    raw = re.sub(
        r"^\s*```(?:json)?\s*",
        "",
        raw,
        flags=re.IGNORECASE,
    )
    raw = re.sub(r"\s*```\s*$", "", raw).strip()

    try:
        result = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise ValueError(
            f"The LLM returned invalid JSON for {description}: {raw}"
        ) from exc

    if not isinstance(result, dict):
        raise ValueError(
            f"The LLM response for {description} must be a JSON object."
        )

    return result
