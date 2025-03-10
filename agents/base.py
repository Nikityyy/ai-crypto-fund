import json
import os
from groq import Groq
from json_repair import repair_json
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def call_agent(system_prompt, human_prompt, prefix="", model=""):
    # defines a function called call_agent that takes a system prompt, a human prompt, a prefix, and a model as input
    if model == "":
        # if the model is not specified, use the default model
        model = "llama-3.3-70b-specdec"
        max_completion_tokens = 8192
        temperature = 0.6
        top_p = 0.9
    else:
        # if the model is specified, parse the model string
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
        # iterates through the chunks of the completion
        token = chunk.choices[0].delta.content or ""
        full_text += token
        
        if not in_thought and "<think>" in full_text:
            # if not in a thought and the "<think>" tag is found
            in_thought = True
            start_idx = full_text.index("<think>")
            full_text = full_text[start_idx + len("<think>"):]
            thoughts = ""
        if in_thought:
            # if in a thought
            if "</think>" in full_text:
                # if the "</think>" tag is found
                end_idx = full_text.index("</think>")
                thoughts += full_text[:end_idx]
                full_text = full_text[end_idx + len("</think>"):]
                in_thought = False
            else:
                # if the "</think>" tag is not found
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
        # if the response text contains a JSON block, remove the block delimiters
        json_text = response_text.split("```json")[1].split("```")[0].strip()
    elif "```" in response_text:
        # if the response text contains a code block, remove the block delimiters
        json_text = response_text.split("```")[1].split("```")[0].strip()
    else:
        # if the response text does not contain a code block, then the block delimiter is not present
        json_text = response_text.strip()
    
    try:
        # try to parse the JSON text, by auto repairing it if necessary
        repaired_text = repair_json(json_text)
        output = json.loads(repaired_text)
    except Exception:
        # if an error occurs, print an error message and return default fallback values
        print("\nError decoding JSON from agent output, returning default fallback values.")
        output = {"max_amounts": {}, "portfolio_risk": "Not assessed"}
    return output