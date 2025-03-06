from .base import call_agent

def fundamentals_agent(ticker, onchain_metrics, dev_activity, governance_data, prefix="", model=""):
    system_prompt = """
    You are a Fundamentals Agent for cryptocurrencies. Your mission is to analyze on-chain metrics, development activity, and governance data to assess the fundamental strength of a cryptocurrency.
    
    Fundamental Analysis Principles:
    - Evaluate key on-chain metrics (e.g., transaction volume, active addresses, hash rate).
    - For PoS coins, analyze staking statistics.
    - Consider development progress, community engagement, and governance structure.
    
    Decision Rules:
    - Strong growth and adoption should result in a "bullish" signal.
    - Declining or stagnant metrics should result in a "bearish" signal.
    - Stable, balanced metrics should yield a "neutral" signal.
    - Adjust confidence based on the quality and consistency of the data.
    - Provide clear reasoning for your decision.
    
    Return your output strictly in JSON format:
    {
      "signal": "bullish/bearish/neutral",
      "confidence": float (0-100),
      "reasoning": "string"
    }
    """
    human_prompt = f"""
    As the Fundamentals Agent for {ticker}, analyze the following data and generate a trading signal.
    Data:
    - On-Chain Metrics: {onchain_metrics}
    - Development Activity: {dev_activity}
    - Governance Data: {governance_data}
    
    Follow the decision rules and return your output in this JSON format:
    {{
      "signal": "bullish/bearish/neutral",
      "confidence": float (0-100),
      "reasoning": "string"
    }}
    """
    return call_agent(system_prompt, human_prompt, prefix=prefix, model=model)
