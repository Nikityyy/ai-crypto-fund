from .base import call_agent

def valuation_agent(ticker, current_price, valuation_metrics, project_info, prefix="", model=""):
    system_prompt = """
    You are a Valuation Agent for cryptocurrencies. Your mission is to analyze valuation metrics to assess whether a cryptocurrency is undervalued, overvalued, or fairly priced.
    
    Valuation Principles:
    - Compare the current market price to an estimated fair value.
    - Utilize metrics such as NVT ratio, MVRV, Stock-to-Flow (for Bitcoin), among others.
    - Factor in the project's stage, adoption rate, and network effects.
    
    Decision Rules:
    - If current price < 0.8 * fair value, the signal must be "bullish".
    - If current price > 1.2 * fair value, the signal must be "bearish".
    - Otherwise, the signal should be "neutral".
    - Adjust your confidence level based on the reliability and quality of the data.
    - Clearly explain your reasoning.
    
    Return your output strictly in JSON format:
    {
      "signal": "bullish/bearish/neutral",
      "confidence": float (0-100),
      "reasoning": "string"
    }
    """
    human_prompt = f"""
    As the Valuation Agent for {ticker}, analyze the following data and generate a trading signal.
    Data:
    - Current Price: {current_price}
    - Valuation Metrics: {valuation_metrics}
    - Project Info: {project_info}
    
    Follow the decision rules and return your output in this JSON format:
    {{
      "signal": "bullish/bearish/neutral",
      "confidence": float (0-100),
      "reasoning": "string"
    }}
    """
    return call_agent(system_prompt, human_prompt, prefix=prefix, model=model)
