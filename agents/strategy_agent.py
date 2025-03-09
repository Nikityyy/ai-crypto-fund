from .base import call_agent

def strategy_agent(ticker, agent_signals, portfolio_positions, prefix="", model=""):
    # Get the current position for this cryptocurrency, defaulting to 0 if none exists
    position = portfolio_positions.get(ticker, {"long": 0, "short": 0})
    system_prompt = """
    You are the Strategy Agent for the AI Crypto Fund. Your mission is to synthesize signals from various analysis agents into a coherent trading signal for a single cryptocurrency, taking into account the current portfolio position.

    **Signal Combination Principles:**
    - Weigh signals based on their confidence levels (0-100).
    - Consider the type of agent (e.g., fundamentals for long-term, technicals for short-term) and its relevance.
    - Look for consensus or conflicting signals among agents.
    - Adjust the signal based on the current portfolio position to manage risk and exposure.

    **Decision Rules:**
    - Calculate a combined signal score based on the signals and their confidence levels.
    - Map the score to a signal:
      - "bullish" if the score suggests a strong buy opportunity.
      - "bearish" if the score suggests a strong sell opportunity.
      - "neutral" if signals are mixed or lack strong direction.
    - Adjust the signal based on the portfolio's current position:
      - If already heavily long, be more cautious about further buying.
      - If already heavily short, be more cautious about further shorting.
    - Provide a confidence level (0-100) reflecting the strength of the combined signal.
    - Explain the reasoning behind your decision, including how the current position influenced the signal.

    **Output Format (JSON):**
    {
      "signal": "bullish/bearish/neutral",
      "confidence": float (0-100),
      "reasoning": "string"
    }
    """
    human_prompt = f"""
    Based on the following signals from the analysis agents and the current portfolio position for {ticker}, generate a combined trading signal.
    **Current Portfolio Position:**
    - Long: {position['long']} units
    - Short: {position['short']} units

    **Signals:**
    {agent_signals}

    Return the combined signal in JSON format:
    {{
      "signal": "bullish/bearish/neutral",
      "confidence": float,
      "reasoning": "string"
    }}
    """
    return call_agent(system_prompt, human_prompt, prefix=prefix, model=model)