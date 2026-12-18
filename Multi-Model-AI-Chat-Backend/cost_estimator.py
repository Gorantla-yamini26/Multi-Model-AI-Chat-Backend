"""Illustrative cost calculator. These are hypothetical example prices only."""
# EXAMPLE rates, not current provider pricing:
EXAMPLE_INPUT_PRICE_PER_MILLION = 0.50
EXAMPLE_OUTPUT_PRICE_PER_MILLION = 1.50


def estimate_cost(input_tokens: int, output_tokens: int) -> float:
    if input_tokens < 0 or output_tokens < 0:
        raise ValueError("Token counts cannot be negative.")
    return (
        input_tokens * EXAMPLE_INPUT_PRICE_PER_MILLION
        + output_tokens * EXAMPLE_OUTPUT_PRICE_PER_MILLION
    ) / 1_000_000
