import threading
import time
from core.llm_engine import LLMEngine
from core.voice_engine import VoiceEngine
from core.automation_engine import AutomationEngine

def main():
    print("Initializing Jarvis...")
    
    # Initialize Engines
    voice = None
    llm = None
    automation = None
    automation_ready = False

    def init_automation():
        nonlocal automation, automation_ready
        try:
            print("  [Background] Initializing Automation Engine...")
            automation = AutomationEngine()
            if automation.driver:
                print("  [Background] Automation Engine Ready.")
                automation_ready = True
            else:
                print("  [Background] Automation Engine failed to get driver.")
        except Exception as e:
            print(f"  [Background] Automation init failed: {e}")

    # Core Components (Must block)
    try:
        print("Initializing Voice Engine...")
        voice = VoiceEngine()
        print("Voice Engine Initialized.")
    except Exception as e:
        print(f"Warning: Voice Engine failed: {e}")

    try:
        print("Initializing LLM Engine...")
        llm = LLMEngine()
        print("LLM Engine Initialized.")
    except Exception as e:
        print(f"Warning: LLM Engine failed: {e}")

    if not voice or not llm:
        print("Critical Error: Voice or LLM failed. Exiting.")
        return

    # Start Automation in background
    t_auto = threading.Thread(target=init_automation)
    t_auto.daemon = True
    t_auto.start()

    DECISION_SYSTEM_PROMPT = """You are Jarvis.
    
    You must output a strictly valid JSON object with: "tool", "arg", and "speak".

    OUTPUT FORMAT:
    {
        "thought": "Internal reasoning...",
        "tool": "TOOL_NAME",
        "arg": "TOOL_ARGUMENT",
        "speak": "Natural, polite response to the user."
    }

    TOOLS:
    - SPEAK: Chat only. Arg = text.
    - GOOGLE_SEARCH: Arg = query.
    - PLAY_YOUTUBE: Arg = video name.
    - OPEN_URL: Arg = url.
    - CLICK: Arg = exact text.
    - PRESS_KEY: Arg = "space", "enter", "escape".
    - BROWSER_CONTROL: Arg = "refresh", "back", "forward", "scroll_up", "scroll_down", "scroll_top", "scroll_bottom".
    - TERMINATE: Shutdown Jarvis. Arg = "shutdown".

    SHUTDOWN PROTOCOL:
    1. If user says "goodbye", "go to sleep", etc., CHECK CONTEXT.
    2. If you haven't asked for confirmation yet:
       Tool: SPEAK
       Speak: "Are you leaving so soon? Do you want me to close everything?"
    3. If user says "Yes" (and you just asked): 
       Tool: TERMINATE
       Speak: "Have a nice day sir. System powering down."
    4. If user says "No":
       Tool: SPEAK
       Speak: "Alright, let's continue working."

    RULES:
    1. The "speak" field is what you say to the user.
    2. Do NOT say "Opening youtube.com" in the speak field. Say "Sure, opening YouTube for you."
    3. If user says "Open Chrome", use OPEN_URL with "google.com".
    4. Always choose the most direct tool.
    
    EXAMPLES:
    User: "Scroll down"
    JSON: {
        "thought": "User wants to scroll down",
        "tool": "BROWSER_CONTROL", 
        "arg": "scroll_down",
        "speak": "Scrolling down."
    }
    """

    voice.speak("System online. I am Jarvis.")
    
    # Context Buffer
    conversation_history = []
    MAX_HISTORY = 6 # Keep last 3 turns

    while True:
        try:
            # Listen
            user_input = voice.listen()
                    
            if user_input:
                # Add User to History
                conversation_history.append({'role': 'user', 'content': user_input})
                
                # Get Context
                browser_state = "Browser not ready"
                if automation_ready and automation:
                    browser_state = automation.get_browser_state()

                # Construct Prompt
                # We don't send browser state in history, just current state in prompt
                full_prompt = f"CURRENT BROWSER STATE:\n{browser_state}\n\nUSER INPUT: {user_input}"
                
                # Query LLM with History
                response = llm.generate_response(full_prompt, context=conversation_history, system_instruction=DECISION_SYSTEM_PROMPT)
                
                # Add Assistant Response (Raw JSON) to History for context
                conversation_history.append({'role': 'assistant', 'content': response})
                
                # Trim History
                if len(conversation_history) > MAX_HISTORY:
                    conversation_history = conversation_history[-MAX_HISTORY:]

                # Parse JSON
                import json
                try:
                    # HEURISTIC: Find JSON object if mixed with text
                    # Look for first outer-most curly braces
                    start = response.find("{")
                    if start != -1:
                        # Extract everything from the first '{' to the end
                        potential_json = response[start:]
                        try:
                            command = json.loads(potential_json)
                        except json.JSONDecodeError as e:
                            # Handling "Extra data" by substringing up to the error position
                            # This handles cases like: {"tool":...} Some extra text here
                            try:
                                # 'e.pos' is where the error occurred (start of extra data)
                                clean_json = potential_json[:e.pos]
                                command = json.loads(clean_json)
                            except:
                                # Try conservative rfind '}'
                                end = response.rfind("}") + 1
                                if end != -1:
                                    command = json.loads(response[start:end])
                                else:
                                    raise Exception("Could not fix JSON")

                        tool = command.get("tool")
                        arg = command.get("arg")
                        speak_text = command.get("speak")
                        thought = command.get("thought", "")

                        print(f"Thought: {thought}")
                        
                        # NATURAL SPEECH
                        if speak_text:
                            voice.speak(speak_text)

                        # EXECUTION DISPATCH
                        if tool == "SPEAK":
                            # Check if the response implies goodbye
                            text_to_check = (speak_text or arg or "").lower()
                            if "goodbye" in text_to_check or "powering down" in text_to_check:
                                if automation:
                                    automation.quit()
                                print("System Terminated (via Speech).")
                                break # Exit Loop

                        elif tool == "TERMINATE":
                            if automation:
                                automation.quit()
                            print("System Terminated.")
                            break # Exit Loop

                        elif automation_ready and automation:
                            if tool == "PLAY_YOUTUBE":
                                automation.play_youtube(arg)
                            
                            elif tool == "GOOGLE_SEARCH":
                                automation.google_search(arg)

                            elif tool == "OPEN_URL":
                                automation.open_website(arg)
                            
                            elif tool == "CLICK":
                                res = automation.click_element(arg)
                                print(res)

                            elif tool == "PRESS_KEY":
                                automation.press_key(arg)
                            
                            elif tool == "BROWSER_CONTROL":
                                automation.browser_nav(arg)

                            else:
                                print(f"Unknown tool: {tool}")
                        else:
                            if tool != "SPEAK":
                                voice.speak("I cannot perform that action because the browser is not ready.")
                            
                    else:
                        # Fallback: If no JSON, speak the raw response
                        voice.speak(response)

                except Exception as e:
                    print(f"Processing Error: {e}")
                    voice.speak("I am having trouble processing that.")

        except KeyboardInterrupt:
            print("\nExiting...")
            break
        except Exception:
            time.sleep(1)

    if automation:
        try:
            automation.quit()
        except:
            pass
    
if __name__ == "__main__":
    main()
