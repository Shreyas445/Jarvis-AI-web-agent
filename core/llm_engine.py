import ollama
from config import OLLAMA_MODEL

class LLMEngine:
    def __init__(self):
        self.model = OLLAMA_MODEL
        self.system_prompt = "You are Jarvis, a helpful and intelligent AI assistant. You are capable of performing tasks on the user's computer. Answer concisely and conversationally."

    def generate_response(self, prompt, context=None, system_instruction=None):
        """
        Generates a response from the LLM.
        :param prompt: User input
        :param context: History context (list of messages)
        :param system_instruction: Custom system prompt for this turn
        :return: String response
        """
        sys_prompt = system_instruction if system_instruction else self.system_prompt
        
        messages = [{'role': 'system', 'content': sys_prompt}]
        if context:
            messages.extend(context)
        
        messages.append({'role': 'user', 'content': prompt})

        try:
            print(f"Thinking ({self.model})...")
            # Using verify=False to ignore SSL issues if any, though likely not needed for localhost
            response = ollama.chat(model=self.model, messages=messages)
            return response['message']['content']
        except Exception as e:
            print(f"Error querying Ollama: {e}")
            return "I apologize, but I am unable to process that request at the moment."

if __name__ == "__main__":
    # Test
    llm = LLMEngine()
    print(llm.generate_response("Hello, who are you?"))
