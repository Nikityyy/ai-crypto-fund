import json
import os
from groq import Groq
from json_repair import repair_json

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def call_agent(system_prompt, human_prompt, prefix="", model=""):
    if model == "":
        model = "llama-3.3-70b-specdec"
        max_completion_tokens = 8192
    else:
        parts = model.split("|")
        model = parts[0]
        max_completion_tokens = int(parts[1]) if len(parts) > 1 else 8192
        temperature = float(parts[2]) if len(parts) > 2 else 0.7
        top_p = float(parts[3]) if len(parts) > 3 else 0.9
        
    completion = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": human_prompt}
        ],
        max_completion_tokens=max_completion_tokens,
        temperature=temperature,
        top_p=top_p,
        stream=True,
        stop=None,
    )
    
    full_text = ""
    thoughts = ""
    in_thought = False
    
    for chunk in completion:
        token = chunk.choices[0].delta.content or ""
        full_text += token
        
        if not in_thought and "<think>" in full_text:
            in_thought = True
            start_idx = full_text.index("<think>")
            full_text = full_text[start_idx + len("<think>"):]
            thoughts = ""
        if in_thought:
            if "</think>" in full_text:
                end_idx = full_text.index("</think>")
                thoughts += full_text[:end_idx]
                full_text = full_text[end_idx + len("</think>"):]
                in_thought = False
            else:
                thoughts += token
                delimiters = [".", "?", "!", "/"]
                words = thoughts.split()
                for delimiter in delimiters:
                    split_words = []
                    for word in words:
                        split_words.extend(word.split(delimiter))
                    words = split_words
                if words:
                    last_5 = " ".join(words[-5:])
                    print(f"\r{prefix} [{last_5}]", end='\x1b[K', flush=True)
    
    print(f"\r{prefix}", end='\x1b[K', flush=True)
    
    response_text = full_text.strip("</think>").strip()
    
    if "```json" in response_text:
        json_text = response_text.split("```json")[1].split("```")[0].strip()
    elif "```" in response_text:
        json_text = response_text.split("```")[1].split("```")[0].strip()
    else:
        json_text = response_text.strip()
    
    try:
        repaired_text = repair_json(json_text)
        output = json.loads(repaired_text)
    except Exception:
        print("\nError decoding JSON from agent output, returning default fallback values.")
        output = {"max_amounts": {}, "portfolio_risk": "Not assessed"}
    return output