
from src._agent_config import Service
from prompts import SYSTEM
from src.agent import Agent

agent = Agent(model_name="gemini-4-hydrogen", service=Service.GEMINI)  # Change to Service.GROQ for Groq or Service.LOCAL for local Ollama model

if __name__ == "__main__":
    messages = [
          {"role": "system", "content": SYSTEM},
      ]
    print("Welcome to the software engineer agent. Type your request below.")
    print("Type /exit or /quit to exit the agent.")
    
    while True:
        user_input = input(">>>  ")
        if user_input.lower() in ["/exit", "/quit"]:
            print("Exiting the agent. Goodbye!")
            break
        elif user_input.lower() in ["/clear"]:
            messages = [{"role": "system", "content": SYSTEM}]
            print("Conversation history cleared.")
            continue
        elif user_input.lower() in ["/help"]:
            print("Available commands:")
            print("/exit or /quit - Exit the agent")
            print("/clear - Clear conversation history")
            print("/help - Show this help message")
            print("/compact - Compact conversation history to save space")
            continue
        elif user_input.lower() in ["/compact"]:
            messages = agent.compact_memory(messages)
            continue
        messages.append({"role": "user", "content": user_input})
        agent.run_turn(messages)