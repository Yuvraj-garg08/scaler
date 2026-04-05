import os
import json
from openai import OpenAI
from environment import EmailTriageEnv
from models import Action
from tasks import TASKS

# Will be initialized in run_baseline to avoid import crash
client = None

def run_baseline(task_name: str, model: str = "gpt-4o"):
    global client
    if not client:
        # Create client locally
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            print("Error: OPENAI_API_KEY is not set. Mocking baseline.")
            return 0.0
        client = OpenAI(api_key=api_key)
        
    env = EmailTriageEnv(task_name=task_name)
    obs = env.reset()
    print(f"\n{'='*50}")
    print(f"--- Starting Task: {env.task_def.name} ({env.task_def.difficulty}) ---")
    print(f"{'='*50}")

    schema = Action.model_json_schema()

    if task_name == "easy":
        objective = "Your objective is to identify any spam email, and DELETE it so it goes to TRASH."
    elif task_name == "medium":
        objective = "Your objective is to find the security check email and REPLY to it with the correct security code."
    elif task_name == "hard":
        objective = "Your objective is to fully triage the inbox. Move the invoice to WORK, sale to SPAM or TRASH, mom's email to PERSONAL, and reply to the urgent request with 'approved'."
    else:
        objective = "Execute the task."

    messages = [
        {"role": "system", "content": f"You are an AI Email Triage agent. {objective} Interact using the provided tool. Read emails first if you need missing information. When you believe you have completed the objective, call `take_action` with action_type='DONE'."},
        {"role": "user", "content": f"Initial observation: {obs.model_dump_json()}"}
    ]

    total_reward = 0.0
    
    while True:
        try:
            response = client.chat.completions.create(
                model=model,
                messages=messages,
                tools=[{
                    "type": "function",
                    "function": {
                        "name": "take_action",
                        "description": "Perform an action in the email triage environment.",
                        "parameters": schema
                    }
                }],
                tool_choice="required"
            )
        except Exception as e:
            print(f"OpenAI API Error: {e}")
            break
            
        msg = response.choices[0].message
        messages.append(msg)
        
        if getattr(msg, 'tool_calls', None):
            tool_call = msg.tool_calls[0]
            try:
                args = json.loads(tool_call.function.arguments)
                action = Action(**args)
                print(f"[ACTION] {action.action_type} | Data: {action.model_dump_json(exclude_unset=True)}")
                
                obs, reward, done, info = env.step(action)
                total_reward += reward
                
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": f"Observation: {obs.model_dump_json()} | Step Reward: {reward}"
                })
                
                if done:
                    score = info.get("success_score", 0.0)
                    print(f"\n[Terminated] Total environment reward: {total_reward:.2f}")
                    print(f"Task Score (Grader): {score}/1.0")
                    return score
                    
            except Exception as e:
                print(f"[ERROR] Failed to execute action step: {e}")
                break
        else:
            print("[ERROR] Agent did not output a tool call despite requested. End trajectory.")
            break

if __name__ == "__main__":
    if not os.environ.get("OPENAI_API_KEY"):
        print("Warning: OPENAI_API_KEY environment variable is not set. The baseline requires it to run.")
    else:
        scores = {}
        for t_name in TASKS.keys():
            scores[t_name] = run_baseline(t_name)
        
        print(f"\n{'='*50}")
        print("--- FINAL BASELINE SCORES ---")
        for t, s in scores.items():
            print(f"Task '{t}': {s}/1.0")
        print(f"{'='*50}")
