
from dotenv import load_dotenv
from langfuse import get_client
from llm import llm

load_dotenv()

langfuse = get_client()

# Start a Langfuse generation
with langfuse.start_as_current_observation(
    as_type="generation",
    name="llm-wiki-token-test",
    input="Explain what an API is in two simple sentences.",
    model="gemma4:31b",
) as generation:

    # Call your existing Ollama Cloud model
    response = llm.invoke(
        "Explain what an API is in two simple sentences."
    )

    # Get the token usage returned by the model
    usage = response.usage_metadata or {}

    input_tokens = usage.get("input_tokens", 0)
    output_tokens = usage.get("output_tokens", 0)
    total_tokens = usage.get("total_tokens", input_tokens + output_tokens)

    # Update the Langfuse generation with its response and usage
    generation.update(
        output=response.content,
        usage_details={
            "input": input_tokens,
            "output": output_tokens,
            "total": total_tokens,
        },
    )

    print("Input tokens:", input_tokens)
    print("Output tokens:", output_tokens)
    print("Total tokens:", total_tokens)

langfuse.flush()
print("Langfuse generation sent successfully.")
