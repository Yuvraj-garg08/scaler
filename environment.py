import copy
from typing import Tuple

from models import Observation, Action, Reward, State, Email
from tasks import TASKS


class EmailTriageEnv:
    def __init__(self, task_name: str = "easy"):
        if task_name not in TASKS:
            raise ValueError(f"Unknown task: {task_name}")
        self.task_def = TASKS[task_name]
        self._state: State = None
        self.reset()

    def reset(self) -> Observation:
        emails_dict = {email.id: email for email in copy.deepcopy(self.task_def.initial_emails)}
        self._state = State(
            emails=emails_dict,
            current_folder="INBOX",
            reply_sent_to={},
            step_count=0
        )
        return self._get_observation(last_status="Environment reset.")

    def _get_observation(self, last_status: str) -> Observation:
        visible_emails = [
            email for email in self._state.emails.values() 
            if email.folder == self._state.current_folder
        ]
        return Observation(
            emails=visible_emails,
            current_folder=self._state.current_folder,
            last_action_status=last_status
        )

    def state(self) -> State:
        return self._state

    def step(self, action: Action) -> Tuple[Observation, float, bool, dict]:
        self._state.step_count += 1
        
        status_msg = ""
        reward_val = 0.0
        done = False

        if action.action_type == "DONE":
            status_msg = "Task marked done by agent."
            done = True
        elif action.action_type == "READ":
            email = self._state.emails.get(action.email_id)
            if not email:
                status_msg = f"Error: Email {action.email_id} not found."
                reward_val -= 0.1
            else:
                if not email.is_read:
                    email.is_read = True
                    reward_val += 0.05  # small reward for reading unread emails
                status_msg = f"Read email {action.email_id}: {email.subject}"
        elif action.action_type == "MOVE":
            email = self._state.emails.get(action.email_id)
            if not email:
                status_msg = f"Error: Email {action.email_id} not found."
                reward_val -= 0.1
            elif not action.folder_name:
                status_msg = "Error: folder_name required for MOVE."
                reward_val -= 0.1
            else:
                old_folder = email.folder
                email.folder = action.folder_name
                status_msg = f"Moved email {action.email_id} from {old_folder} to {action.folder_name}."
                reward_val += 0.1
        elif action.action_type == "REPLY":
            email = self._state.emails.get(action.email_id)
            if not email:
                status_msg = f"Error: Email {action.email_id} not found."
                reward_val -= 0.1
            elif not action.reply_body:
                status_msg = "Error: reply_body required for REPLY."
                reward_val -= 0.1
            else:
                self._state.reply_sent_to[action.email_id] = action.reply_body
                status_msg = f"Replied to {action.email_id}."
                reward_val += 0.1
        elif action.action_type == "DELETE":
            email = self._state.emails.get(action.email_id)
            if not email:
                status_msg = f"Error: Email {action.email_id} not found."
                reward_val -= 0.1
            else:
                email.folder = "TRASH"
                status_msg = f"Deleted email {action.email_id} (Moved to TRASH)."
                reward_val += 0.1
        elif action.action_type == "SWITCH_FOLDER":
            if not action.folder_name:
                status_msg = "Error: folder_name required for SWITCH_FOLDER."
                reward_val -= 0.1
            else:
                self._state.current_folder = action.folder_name
                status_msg = f"Switched to folder {action.folder_name}."

        if self._state.step_count >= self.task_def.max_steps:
            done = True
            status_msg += " (Max steps reached)"

        # Calculate grader score if done
        if done:
            final_score = self.task_def.grader(self._state)
            # Incorporate the final score heavily into the reward
            reward_val += final_score * 10.0  # scale final score for RL clarity
            info = {"success_score": final_score}
        else:
            info = {}

        obs = self._get_observation(last_status=status_msg)
        return obs, reward_val, done, info
