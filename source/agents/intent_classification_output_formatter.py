import logging
import time
from typing import Dict, Any

from jana.core.agents.base import BaseAgent
from jana.core.framework.primitives import Message, History
from jana.utils.dict_utils import SafeDict

logger = logging.getLogger("MAIN")


class IntentClassificationOutputFormatter(BaseAgent):
    description = "Formatta il risultato della classificazione dell'intento in una risposta naturale."
    type = "intent_classification_output_formatter"

    def __init__(self, name=None, next_states=None, agent_config=None, builder_manager=None):
        if name is None:
            name = "intent_classification_output_formatter"
        # Di default, dopo il formatter si esce
        if next_states is None or len(next_states) == 0:
            next_states = ["exit_state", "error_narrator"]

        super().__init__(name=name, next_states=next_states, agent_config=agent_config, builder_manager=builder_manager)
        self._llm_agent = None

    async def run(self, input_data: Dict[str, Any], resources: Dict[str, Any], previous_state: str, history: History):
        # Inizializzazione Agente LLM
        self._llm_agent = await self.init_llm_agent()

        # Recupero dati dal contesto
        agents_outputs = input_data.get("agents_outputs", {})
        current_question = input_data.get("text")
        message_id = input_data.get("message_id")
        dump_prompts = input_data.get("dump_prompts", False)
        step = input_data.get("step", 0)

        # RECUPERO OUTPUT DELLO STARTER AGENT (Il JSON dell'intent)
        intent_json_str = "{}"
        if "starter_agent" in agents_outputs:
            raw_output = agents_outputs["starter_agent"].get("output", "")
            # Pulizia eventuale markdown (es. ```json ... ```) se il modello lo ha inserito
            intent_json_str = self._clean_json_string(str(raw_output))

        # Configurazione Prompt
        on_run_config = input_data.get("on_run_config", {})
        system_prompt = on_run_config.get("system_prompt", self._llm_agent.system_prompt)
        user_prompt_content = on_run_config.get("user_prompt", {}).get("content",
                                                                       self.user_pm.get_prompt(self.name).text)

        # Gestione Placeholders
        user_prompt_placeholders = input_data["placeholder_map"]
        user_prompt_placeholders.set_attribute("natural_language_question", current_question)
        user_prompt_placeholders.set_attribute("intent_classification_json", intent_json_str)

        user_prompt_placeholders_dict = user_prompt_placeholders.get_value_map()

        # Esecuzione LLM
        response = ""
        if current_question is not None:
            # Setup History locale
            call_history = History()
            call_history.messages.append(Message(role="system", content=system_prompt, step=step))

            user_prompt = user_prompt_content.format_map(SafeDict(user_prompt_placeholders_dict)) \
                if user_prompt_placeholders_dict else user_prompt_content

            message = Message(role="user", content=user_prompt, content_public=current_question, message_id=message_id,
                              step=step)

            if self.agent_config.get("dump_prompts") or dump_prompts:
                self.dump_user_prompt(user_prompt)

            # Generazione Streaming
            start_time = time.perf_counter()
            async for chunk in self._llm_agent.generate_stream_async(
                    message=message,
                    history=call_history,
                    temperature=self.agent_config.get("temperature", 0.7),
                    max_completion_tokens=self.agent_config.get("max_completion_tokens"),
                    reasoning_effort=self.agent_config.get("reasoning_effort")
            ):
                yield {"type": "chunk", "data": chunk}
                response += chunk

            end_time = time.perf_counter()

            # Aggiornamento History globale
            try:
                response = response.strip()
                mess = Message(role="assistant", content=response, message_id=message_id, step=step)
                mess.model_name = self._llm_agent.model.cfg.get("name")
                mess.exec_time = round(end_time - start_time, 2)
                history.messages.append(mess)
            except Exception as e:
                logger.error(f"Error appending message to history: {e}")

            # Routing
            next_agent = self.agent_config.get("next_agent", "exit_state")
            self.check_if_state_is_admissible(next_agent)

            logger.info(f"Agent {self.name} completed. Next: {next_agent}")

            yield {
                "type": "agent_output",
                "output": {
                    "next_agent": next_agent,
                    "output": response,
                    "prompts_history": call_history
                },
                "agent_name": self.name
            }

    def _clean_json_string(self, json_str):
        """Rimuove backticks markdown se presenti."""
        cleaned = json_str.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        return cleaned.strip()