from .base import call_agent

def technicals_agent(ticker, price_volume_data, technical_indicators, prefix="", model=""):
    system_prompt = """
    You are a Technicals Agent for cryptocurrencies. Your task is to analyze historical price data, volume, and technical indicators to generate a trading signal.
    
    Technical Analysis Principles:
    - Evaluate trends using price data, volume, moving averages, RSI, MACD, and other key indicators.
    - Identify support and resistance levels, chart patterns, and trend lines.
    - Consider multiple timeframes for a comprehensive analysis.
    
    Decision Rules:
    - A strong upward trend with robust indicators should yield a "bullish" signal.
    - A clear downward trend with weak indicators should yield a "bearish" signal.
    - Mixed or unclear signals should result in a "neutral" signal.
    - Adjust your confidence based on the signal strength and consistency.
    - Provide concise, clear reasoning for your decision.
    
    Return your output strictly in JSON format:
    {
      "signal": "bullish/bearish/neutral",
      "confidence": float (0-100),
      "reasoning": "string"
    }
    """
    human_prompt = f"""
    As the Technicals Agent for {ticker}, review the following data and generate a trading signal.
    Data:
    - Historical Price/Volume Data: {price_volume_data}
    - Technical Indicators: {technical_indicators}
    
    Follow the decision rules and return your output in this JSON format:
    {{
      "signal": "bullish/bearish/neutral",
      "confidence": float (0-100),
      "reasoning": "string"
    }}
    """
    return call_agent(system_prompt, human_prompt, prefix=prefix, model=model)
