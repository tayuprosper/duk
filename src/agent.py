from groq import Groq 
from openai import OpenAI
from _agent_config import AgentConfig, Service
from ollama import ChatResponse, chat
import json
from src.agentlocal.tools.tools_schema import tool_schemas
from src.agentlocal.tools.tools import tools
from dotenv import load_dotenv
import os


load_dotenv()
# get api keys from environment variables
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

class Agent(AgentConfig):
    def __init__(self, model_name: str, service: Service):
        super().__init__(model_name, service)
        if self.service == Service.GEMINI:
            self.client = OpenAI(api_key=GEMINI_API_KEY, base_url="https://generativelanguage.googleapis.com/v1beta/openai")
        elif self.service == Service.GROQ:
            self.client = Groq()
        else:
            self.client = None
            
    def run_turn(self, messages: list) -> None:
        if self.service == Service.GEMINI:
            self.run_with_gemini(messages)
        elif self.service == Service.GROQ:
            self.run_turn_groq(messages)
        else:
            self.run_turn_local(messages)

    #========================= Run a single turn of the again with local ollama model ============================
    def run_turn_local(self, messages: list) -> None:
        no_tool_strikes = 0
        for _ in range(300):
            response: ChatResponse = chat(
                model=self.model_name,
                tools=tool_schemas,
                messages=messages,
            )

            messages.append(response.message)
            # if response.message.thinking:
            #   print("Thinking:", response.message.thinking)
            if response.message.content:
                print("Content:", response.message.content)

            # Stop the loop once the model finishes and makes no more tool calls
            if not response.message.tool_calls:
                text = (response.message.content or "").upper()
                # If it explicitly says it's done or asks a question, exit cleanly
                if text == "TASK COMPLETED":
                    break
            
            if response.message.tool_calls:
                for tc in response.message.tool_calls:
                    no_tool_strike = 0
                    if tc.function.name in tools:
                        print("Calling:", tc.function.name, "With args:", tc.function.arguments)
                        try:
                            results = tools[tc.function.name](**tc.function.arguments)
                        except Exception as e:
                            results = f"Error: {e}"
                        print("Result:", results)
                        messages.append({
                            "role": "tool",
                            "tool_name": tc.function.name,
                            "content": str(results),
                        })
                    else:
                        messages.append({
                            "role": "tool",
                            "tool_name": tc.function.name,
                            "content": f"Error: Unknown tool '{tc.function.name}'",
                        })
                continue
        
            no_tool_strikes += 1
            if no_tool_strikes >= 5:
                print( "[Agent stopped: model finished responding without TASK COMPLETED marker]")
                break

            messages.append({
                "role": "user",
                "content": (
                    "If you still have steps left, call the next tool now. If all"
                    " work is finished, reply with TASK COMPLETED."
                ),
            })
            
        
    #======================== Run turn with groq model online ============================
    def run_turn_groq(self, messages: list) -> None:
        for _ in range(300):
            no_tool_strikes = 0
            response  = self.client.chat.completions.create(
                model=self.model_name,
                tools=tool_schemas,
                messages=messages,
            )
        
            messages.append(response.choices[0].message)
            if response.choices[0].message.tool_calls:
                for tool_call in response.choices[0].message.tool_calls:
                    if tool_call.function.name in tools:
                        try:
                            args = json.loads(tool_call.function.arguments)
                            result = tools[tool_call.function.name](**args)
                        except Exception as e:
                            result = f"Error executing function {tool_call.function.name}: {e}"
                    else:
                        result = f"The function you tried to call does not exist"
                    messages.append({
                        'role': "tool",
                        "tool_call_id": tool_call.id,
                        "content": str(result), 
                    }) 
                continue
            else:
                if response.choices[0].message.content:
                    print(response.choices[0].message.content)
                break
            
    def run_with_gemini(self, messages: list) -> None:
        for _ in range(300):
            response = self.client.chat.completions.create(
                model=self.model_name,
                tools=tool_schemas,
                messages=messages,
            ) 
            
            messages.append(response.choices[0].message)
            if response.choices[0].message.tool_calls:
                for tool_call in response.choices[0].message.tool_calls:
                    if tool_call.function.name in tools:
                        try:
                            args = json.loads(tool_call.function.arguments)
                            result = tools[tool_call.function.name](**args)
                        except Exception as e:
                            result = f"Error executing function {tool_call.function.name}: {e}"
                    else:
                        result = f"The function you tried to call does not exist"
                    messages.append({
                        'role': "tool",
                        "tool_call_id": tool_call.id,
                        "content": str(result), 
                    }) 
                continue
            else:
                if response.choices[0].message.content:
                    print(response.choices[0].message.content)
                break
            
        