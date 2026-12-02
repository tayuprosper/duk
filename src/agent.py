from groq import BadRequestError, Groq 
from openai import  OpenAI, NotFoundError, AuthenticationError, RateLimitError, APIConnectionError, APIStatusError
from ._agent_config import AgentConfig, Service
from .tools.tools_schema import tool_schemas
from .tools.tools import tools
from ollama import chat
import ollama
import json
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
            self.client = OpenAI(api_key=os.getenv("GROQ_API_KEY"), base_url="https://api.groq.com/openai/v1")
        else:
            self.client = None
    
    def _call_openai(self, messages):
        try:
            return self.client.chat.completions.create(
                model=self.model_name,
                tools=tool_schemas,
                messages=messages,
            )
        except NotFoundError as e:
            print("Model not found:", e.message)
        except AuthenticationError:
            print("Bad API key")
        except RateLimitError:
            print("Rate limit hit")
        except BadRequestError as e:
            # Gemini sends a bad key as 400
            print("Bad request:", e.message)
        except APIConnectionError:
            print("Network problem")
        except APIStatusError as e:
            print(e.status_code, e.message)
        return None
    
    
    def _call_ollama(self, messages):
        try:
            return chat(model=self.model_name, tools=tool_schemas, messages=messages)
        except ollama.ResponseError as e:
            if e.status_code == 404:
                print(f"Model not found. Run: ollama pull {self.model_name}")
            else:
                print(e.status_code, e.error)
        except ConnectionError:
            print("Ollama is not running")
        return None


    def run_turn(self, messages: list) -> None:
        if self.service in (Service.GEMINI, Service.GROQ):
            self.run_turn_openai(messages)
        else:
            self.run_turn_local(messages)

    #======================== Run turn with OpenAI (works both for GROQ and Gemini) model online ============================
    def run_turn_openai(self, messages: list) -> None:
        no_tool_strikes = 0
        for _ in range(300):
            response = self._call_openai(messages)
            if response is None:
                return
            messages.append(response.choices[0].message)
            if response.choices[0].message.content:
                print("Content:", response.choices[0].message.content)

            # Stop the loop once the model finishes and makes no more tool calls
            if not response.choices[0].message.tool_calls:
                text = (response.choices[0].message.content or "").upper()
                # If it explicitly says it's done or asks a question, exit cleanly
                if text == "TASK COMPLETED":
                    return
            
            if response.choices[0].message.tool_calls:
                for tc in response.choices[0].message.tool_calls:
                    if tc.function.name in tools:
                        print("Calling:", tc.function.name, "With args:", tc.function.arguments)
                        try:
                            
                            args = json.loads(tc.function.arguments)
                            results = tools[tc.function.name](**args)
                        except Exception as e:
                            results = f"Error: {e}"
                        print("Result:", results)
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tc.id,
                            "content": str(results),
                        })
                    else:
                        messages.append({
                            "role": "tool",
                            "tool_call_id": tc.id,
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
    def run_turn_local(self, messages: list) -> None:
        for _ in range(300):
            response = self._call_ollama(messages) 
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
            
    
