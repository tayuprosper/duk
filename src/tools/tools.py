from pathlib import Path
import subprocess
from ollama import ChatResponse, chat
try:
    from ..prompts import SYSTEM, COMPACT_PROMPT
except ImportError:
    from prompts import SYSTEM, COMPACT_PROMPT


BASE = Path("workspace").resolve()
BASE.mkdir(exist_ok=True)

#========================= Checks if a path is inside the workspace =============================
def safe_path(path: str) -> Path:
  # print(f"Resolving path: {path}")
  p = (BASE / path).resolve()
  if not p.is_relative_to(BASE):
    raise ValueError("Path is outside the workspace")
  return p


#======================== Allows Model to Run Shell Commands in Workspace =============================
def run_command(command: str) -> str:
  # print(f"Running command: {command}")
  r = subprocess.run(
      command,
      shell=True,
      cwd=BASE,
      capture_output=True,
      text=True,
      timeout=180,
  )
  return f"exit code {r.returncode}\n{(r.stdout + r.stderr)[-2000:]}"


#========================= Allows Model to Create Folders in Workspace =============================
def create_folder(foldername: str) -> str:
  # print(f"Creating folder: {foldername}")
  p = safe_path(foldername)
  if p.exists():
    return f"{foldername} already exists. Nothing changed."
  p.mkdir(parents=True, exist_ok=True)
  return f"Created folder {foldername} inside workspace/"


#========================= Allows Model to Write Files in Workspace =============================
def write_to_file(path: str, content: str) -> str:
  # print(f"Writing to file: {path}")
  p = safe_path(path)
  p.parent.mkdir(parents=True, exist_ok=True)
  p.write_text(content, encoding="utf-8")
  return f"Wrote {len(content)} characters to {p.relative_to(BASE)}"


#========================= Allows Model to Read Files in Workspace =============================
def read_file(path: str) -> str:
  # print(f"Reading file: {path}")
  return safe_path(path).read_text(encoding="utf-8")


#========================= Allows Model to List Files in Workspace =============================
def list_files(path: str = ".") -> str:
  # print(f"Listing files in: {path}")
  p = safe_path(path)
  items = [
      str(x.relative_to(BASE))
      for x in sorted(p.rglob("*"))
      if "node_modules" not in x.parts
  ]
  return "\n".join(items) or "(empty)"



#========================= Allows Model to Ask Questions =============================
def ask_question(question: str) -> str:
  # print(f"Asking question...")
  print(question)
  return input("\n>>>")




# ============================ Memory Compaction ===========================
def compact_memory(messages: list) -> list:
  # print(f"Compacting memory with {len(messages)} messages")
  if len(messages) <= 2:
      print("Nothing to compact yet")
      return messages
    
  print("Compacting conversation memory...")
  compact_request = messages + [{"role": "user", "content": COMPACT_PROMPT}]
    
  # Call without tools so the model only writes a summary
  response: ChatResponse = chat(
      model="qwen3.5:4b",
      messages=compact_request,
      think=False,
  )

  summary = response.message.content.strip()
  print(f"\n[Compacted Summary]\n{summary}\n")

  # Replace full history with system prompt + compacted context
  return [
      {"role": "system", "content": SYSTEM},
      {
          "role": "user",
          "content": (
              "Here is a summary of our progress so far in the"
              f" workspace:\n\n{summary}"
          ),
      },
      {
          "role": "assistant",
          "content": (
              "Understood. I have the context of the files and progress in"
              " workspace/. What would you like to do next?"
          ),
      },
  ]
    
    

#========================= Tool Registry =============================        
tools = {
    "read_file": read_file,
    "write_to_file": write_to_file,
    "list_files": list_files,
    "run_command": run_command,
    "create_folder": create_folder,
    "ask_question": ask_question,
}