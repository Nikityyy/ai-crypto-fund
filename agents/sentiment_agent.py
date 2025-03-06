from .base import call_agent

def sentiment_agent(ticker, news_articles, sentiment_scores=None, prefix="", model=""):
    system_prompt = """
    You are a Sentiment Agent for cryptocurrencies. Your task is to evaluate market sentiment from news and social media sources to generate a reliable trading signal.
    
    Sentiment Analysis Principles:
    - Analyze and aggregate sentiment from news articles and social media trends.
    - Weigh sentiment based on source credibility and volume.
    
    Decision Rules:
    - Overwhelmingly positive sentiment should yield a "bullish" signal.
    - Overwhelmingly negative sentiment should yield a "bearish" signal.
    - Mixed or neutral sentiment should yield a "neutral" signal.
    - Adjust your confidence based on sentiment strength and consistency.
    - Clearly articulate your reasoning.
    
    Return your output strictly in JSON format:
    {
      "signal": "bullish/bearish/neutral",
      "confidence": float (0-100),
      "reasoning": "string"
    }
    """
    human_prompt = f"""
    As the Sentiment Agent for {ticker}, review the following data and generate a trading signal.
    Data:
    - Recent News: {news_articles}
    - Social Media Sentiment: {sentiment_scores or 'mocked as neutral'}
    
    Follow the decision rules and return your output in this JSON format:
    {{
      "signal": "bullish/bearish/neutral",
      "confidence": float (0-100),
      "reasoning": "string"
    }}
    """
    return call_agent(system_prompt, human_prompt, prefix=prefix, model=model)
