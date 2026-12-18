
import os
from dotenv import load_dotenv
from langfuse import get_client

load_dotenv()

langfuse = get_client()

with langfuse.start_as_current_observation(
    as_type="span",
    name="llm-wiki-test",
) as span:
    span.update(
        input="Testing Langfuse connection",
        output="Langfuse trace test completed",
    )

langfuse.flush()

print("Test observation sent to Langfuse.")
