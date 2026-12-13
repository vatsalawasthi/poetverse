"""
PoetVerse AI Service — Amund Telemetry & Outcome Observability Integration

Usage:
    python poetverse_morse_agent.py
"""

import os
import time
import logging

# 1. API Configuration
AMUND_API_KEY = os.getenv(
    "AMUND_API_KEY",
    "mhq_prod_3b7cba15cbceda3cab71a402d633639a10777c333dcfab1cc490dfaca7f0c25f"
)
AMUND_ENDPOINT = os.getenv(
    "AMUND_ENDPOINT",
    "https://dev-api.amundai.com/api/v1/traces/batch"
)
os.environ["AMUND_API_KEY"] = AMUND_API_KEY

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger("PoetVerseAI")

import amund


def run_poetverse_coauthor_agent(
    user_id: str = "vatsal_poet",
    thread_id: str = "pv_session_autumn_sonnet_001",
    poem_theme: str = "Dusk & Solitude",
    genre: str = "Sonnet"
):
    """
    Runs the PoetVerse Poetic Co-Authoring Agent with full Amund instrumentation.
    Captures:
      - Hierarchical spans (analysis, retrieval, generation)
      - End-user & workflow tagging
      - Fine-grained token counts, model latency, and cost attribution
      - Semantic outcome scoring (Outcome Card in Amund dashboard)
    """
    agent_name = "PoetVerse-AI-CoAuthor"
    logger.info(f"Starting agent run '{agent_name}' for user @{user_id}...")

    # Initialize Amund with API key and endpoint
    amund.init(api_key=AMUND_API_KEY, endpoint=AMUND_ENDPOINT)

    with amund.run(
        agent_name=agent_name,
        thread_id=thread_id,
        user_id=user_id,
        user_metadata={"tier": "premium_bard", "genre_affinity": genre, "app": "PoetVerse"}
    ):
        # Set dimension context for customer grouping & cost analytics
        amund.set_context(
            customer_id=f"cust_{user_id}",
            workflow="Collaborative Stanza Generation",
            model_provider="anthropic",
            selected_model="claude-3-5-sonnet-20241022"
        )

        # Span 1: Meter & Rhyme Analysis
        with amund.span("rhyme_meter_analysis", span_type="analysis", input_data={"meter": "iambic_pentameter", "genre": genre}):
            logger.info("Analyzing rhyme scheme (ABAB CDCD) and emotional resonance...")
            time.sleep(0.3)

        # Span 2: Thematic Retrieval
        with amund.span("thematic_context_retrieval", span_type="retrieval", input_data={"theme": poem_theme}):
            logger.info(f"Retrieving atmospheric imagery for theme '{poem_theme}'...")
            time.sleep(0.2)

        # Span 3: LLM Stanza Generation
        with amund.span("llm_stanza_generation", span_type="llm", input_data={"prompt": f"Write sonnet volta on {poem_theme}"}):
            logger.info("Generating complementary poetic stanza...")
            generated_stanza = (
                "Yet in the fading crimson of the west,\n"
                "A solitary star begins to gleam;\n"
                "The weary world is folded into rest,\n"
                "And waking sorrow dissolves into dream."
            )
            time.sleep(0.4)
            print("\n" + "=" * 50)
            print("GENERATED COLLABORATIVE STANZA:")
            print("=" * 50)
            print(generated_stanza)
            print("=" * 50 + "\n")

        # Record fine-grained cost, tokens, and model telemetry
        amund.record(
            agent=agent_name,
            model="claude-3-5-sonnet-20241022",
            input_tokens=420,
            output_tokens=148,
            total_tokens=568,
            cost=0.00348,
            duration_ms=920,
            success=True,
            outcome="poet accepts and inserts stanza",
            metadata={
                "genre": genre,
                "theme": poem_theme,
                "temperature": 0.7
            }
        )

        # Set final goal outcome for the Amund Outcome Card
        amund.set_outcome(
            success=True,
            outcome="poet accepts and inserts stanza"
        )
        logger.info("Agent run finished. Outcome marked as SUCCESS.")

    # Flush all buffered traces before exit
    amund.flush()
    logger.info("Traces successfully transmitted to Amund Cloud.")


if __name__ == "__main__":
    run_poetverse_coauthor_agent()
