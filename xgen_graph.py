"""
XGen Studio - LangGraph Core Logic
Implements the agentic workflow from Research to Final Output.
"""

from typing import TypedDict, List, Optional, Dict
from langgraph.graph import StateGraph, END
import xgen_prompts as prompts
import xgen_llm as llm

class XGenState(TypedDict):
    # Inputs
    topic: str
    niche: str
    content_type: str
    audience_level: str
    vibe: str
    product_to_sell: str # New: Target product for the sales storytelling
    word_count: int
    temperature: float
    humanization_level: float
    use_fast_mode: bool
    
    # Internal State
    research_data: Optional[str]
    selected_angle: Optional[str]
    selected_hook: Optional[str]
    raw_content: Optional[str]
    humanized_content: Optional[str]
    vibe_adapted_content: Optional[str]
    image_prompts: List[str]
    
    # Flags/Metadata
    status: str
    random_seed: str

# Standardize on Llama 3.3 70B for brand storytelling quality
BRAND_MODEL = "meta-llama/llama-3.3-70b-instruct"

def research_node(state: XGenState) -> XGenState:
    state["status"] = "Deeply scouring for brand ammunition..."
    user_prompt = f"Topic: {state['topic']}\nNiche: {state['niche']}\nProduct: {state['product_to_sell']}"
    research = llm.call_llm(
        system_prompt=prompts.RESEARCH_AGENT_PROMPT, 
        user_prompt=user_prompt, 
        model=BRAND_MODEL,
        use_groq=state["use_fast_mode"],
        temperature=state["temperature"]
    )
    state["research_data"] = research
    return state

def angle_node(state: XGenState) -> XGenState:
    state["status"] = "Drafting the Viral Brand Arc..."
    user_prompt = f"Research Data: {state['research_data']}\nAudience: {state['audience_level']}\nProduct: {state['product_to_sell']}"
    angle = llm.call_llm(
        system_prompt=prompts.ANGLE_GENERATOR_PROMPT, 
        user_prompt=user_prompt, 
        model=BRAND_MODEL,
        use_groq=state["use_fast_mode"],
        temperature=state["temperature"]
    )
    state["selected_angle"] = angle
    return state

def hook_node(state: XGenState) -> XGenState:
    state["status"] = "Architecting psychological hooks..."
    user_prompt = f"Angle: {state['selected_angle']}\nContent Type: Brand storytelling\nProduct: {state['product_to_sell']}"
    hook = llm.call_llm(
        system_prompt=prompts.HOOK_ARCHITECT_PROMPT, 
        user_prompt=user_prompt, 
        model=BRAND_MODEL,
        use_groq=state["use_fast_mode"],
        temperature=state["temperature"]
    )
    state["selected_hook"] = hook
    return state

def writer_node(state: XGenState) -> XGenState:
    state["status"] = "Writing cohesive brand story..."
    user_prompt = (
        f"Hook: {state['selected_hook']}\n"
        f"Research: {state['research_data']}\n"
        f"Target Word Count: {state['word_count']}\n"
        f"Audience: {state['audience_level']}\n"
        f"Angle: {state['selected_angle']}\n"
        f"Product to Sell: {state['product_to_sell']}\n"
        f"Randomization: {state['random_seed']}"
    )
    # Scale max_tokens: ~2 tokens per word to be safe
    max_tokens = max(1000, state.get('word_count', 300) * 2)
    
    content = llm.call_llm(
        system_prompt=prompts.CONTENT_WRITER_PROMPT.format(
            audience_level=state['audience_level'], 
            product_to_sell=state['product_to_sell'],
            word_count=state.get('word_count', 300)
        ), 
        user_prompt=user_prompt, 
        model=BRAND_MODEL,
        use_groq=state["use_fast_mode"],
        temperature=state["temperature"],
        max_tokens=max_tokens
    )
    state["raw_content"] = content
    return state

def humanizer_node(state: XGenState) -> XGenState:
    state["status"] = "Injecting human soul and cadence..."
    human_temp = 0.7 + (state["humanization_level"] * 0.4) 
    user_prompt = f"Content: {state['raw_content']}"
    
    # Scale max_tokens for humanization as well
    max_tokens = max(1000, state.get('word_count', 300) * 2)
    
    humanized = llm.call_llm(
        system_prompt=prompts.HUMANIZER_PROMPT, 
        user_prompt=user_prompt, 
        model=BRAND_MODEL,
        use_groq=state["use_fast_mode"],
        temperature=human_temp,
        max_tokens=max_tokens
    )
    state["humanized_content"] = humanized
    return state

def vibe_node(state: XGenState) -> XGenState:
    state["status"] = f"Adapting to {state['vibe']} culture..."
    user_prompt = f"Content: {state['humanized_content']}\nVibe: {state['vibe']}"
    vibe_adapted = llm.call_llm(
        system_prompt=prompts.CULTURAL_VIBE_PROMPT.format(user_input_vibe=state['vibe']), 
        user_prompt=user_prompt, 
        model=BRAND_MODEL,
        use_groq=state["use_fast_mode"],
        temperature=state["temperature"]
    )
    state["vibe_adapted_content"] = vibe_adapted
    return state

def image_prompt_node(state: XGenState) -> XGenState:
    state["status"] = "Generating visual prompts..."
    user_prompt = f"Post content: {state['vibe_adapted_content']}"
    prompts_text = llm.call_llm(
        system_prompt=prompts.IMAGE_PROMPT_GENERATOR_PROMPT, 
        user_prompt=user_prompt, 
        model=BRAND_MODEL,
        use_groq=True, # Always use fast mode for image prompts
        temperature=0.8
    )
    # Parse lines as individual prompts, removing numbering/bullets
    if prompts_text:
        lines = prompts_text.split("\n")
        parsed = []
        for line in lines:
            clean = line.strip()
            if not clean: continue
            # Remove "1. ", "- ", etc.
            import re
            clean = re.sub(r'^\d+[\.\)]\s*', '', clean)
            clean = re.sub(r'^[\-\*]\s*', '', clean)
            if clean:
                parsed.append(clean)
        state["image_prompts"] = parsed[:4] # Exactly 4
    else:
        state["image_prompts"] = []
    return state

def create_xgen_graph():
    workflow = StateGraph(XGenState)
    
    workflow.add_node("research", research_node)
    workflow.add_node("angle", angle_node)
    workflow.add_node("hook", hook_node)
    workflow.add_node("writer", writer_node)
    workflow.add_node("humanizer", humanizer_node)
    workflow.add_node("vibe", vibe_node)
    workflow.add_node("image_prompt", image_prompt_node)
    
    workflow.set_entry_point("research")
    workflow.add_edge("research", "angle")
    workflow.add_edge("angle", "hook")
    workflow.add_edge("hook", "writer")
    workflow.add_edge("writer", "humanizer")
    workflow.add_edge("humanizer", "vibe")
    workflow.add_edge("vibe", "image_prompt")
    workflow.add_edge("image_prompt", END)
    
    return workflow.compile()

app = create_xgen_graph()
