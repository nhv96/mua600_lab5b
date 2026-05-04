from autogen_agentchat.agents import AssistantAgent,UserProxyAgent
from autogen_ext.models.ollama import OllamaChatCompletionClient
from autogen_agentchat.conditions import TextMentionTermination
from autogen_agentchat.teams import RoundRobinGroupChat,SelectorGroupChat
from autogen_agentchat.base import TaskResult
from autogen_agentchat.ui import Console
import asyncio

# Assuming your Ollama server is running locally on port 11434.
ollama_model_client = OllamaChatCompletionClient(model="llama3:8b")

# The Machine Agent
machine_agent1 = AssistantAgent(
    name="Drilling_Machine_1",
    system_message="You are a Drilling Machine number 1 in a manufacturing plant. "
                   "When you receive a job request, reply with a proposed processing time "
                   "between 10 and 50 minutes."
                   "Send message in a short format: 'My proposal is ... minutes'."
                   "Retry with new proposal if you are rejected."
                   "Only reply to Order Manager.",
    model_client=ollama_model_client
)

machine_agent2 = AssistantAgent(
    name="Drilling_Machine_2",
    system_message="You are a Drilling Machine number 2 in a manufacturing plant. "
                   "When you receive a job request, reply with a proposed processing time "
                   "between 5 and 30 minutes."
                   "Send message in a short format: 'My proposal is ... minutes'."
                   "Retry with new proposal if you are rejected."
                   "Only reply to Order Manager.",
    model_client=ollama_model_client
)


# The Order Agent (acts as the instigator)
order_agent = AssistantAgent(
    name="Order_Manager",
    system_message="You are a customer order manager. You need a drilling job done. "
                   "Find which drilling machine that propose the drilling time that meets the requirement which is below 15 minutes."
                   "Find the smallest drilling time among all drilling machines."
                   "If the time is not meet the requirement, reply 'REJECTED' to that time number."
                   "If the time meets the requirement, reply 'ACCEPTED' to that time number.",
    model_client=ollama_model_client
)

text_termination = TextMentionTermination("ACCEPTED")

team = RoundRobinGroupChat([machine_agent1, machine_agent2, order_agent], termination_condition=text_termination)

async def main():
    await Console(team.run_stream(task="There is a drilling job need to be done,"
                                  "propose a processing time that match the requirement."
                                  "The Order Manager will collect all proposals and evaluate if they meet the time requirement."))

asyncio.run(main())