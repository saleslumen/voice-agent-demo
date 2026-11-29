import unittest
from unittest.mock import AsyncMock, MagicMock

from flow import flow as billing_flow
from pipecat.flows.types import NO_RESPONSE
from saleslumen.cx.ports.workflow import AnswerAccepted, WorkflowAsk, WorkflowArgument, WorkflowDone
from saleslumen.cx.testing.harness import TestHarness
from tools import BillingState

PHONE = "5550102000"
PHONE_UTTERANCE = "five five five zero one zero two zero zero zero"
CODE = "one two three"


class FakeBillingWorkflow:
    def __init__(self) -> None:
        self.active = False
        self.execution_id = "exec-1"
        self.schedule = MagicMock()
        self.close = AsyncMock()
    async def start(self, workflow_id: str, request: str, call_key: str, attempt: int):
        self.active = True
        return WorkflowAsk(
            label="Confirm refund?",
            sequence=1,
            signal="confirm",
            step_path="confirm",
            arguments=(WorkflowArgument(name="accepted", json_type="boolean"),),
        )
    async def answer(self, sequence: int, payload: dict):
        return AnswerAccepted(WorkflowDone(outcome="succeeded", line="Your refund ships soon."))


class BillingHarnessTest(unittest.IsolatedAsyncioTestCase):
    async def test_billing_greeting(self):
        harness = TestHarness(billing_flow)
        await harness.greeting()
        self.assertEqual(harness.last_spoken(), "Hi, thanks for calling Saleslumen. What is the phone number on your account?")

    async def test_billing_account_then_passcode_to_help(self):
        harness = TestHarness(billing_flow)
        await harness.invoke_tool("find_account", utterance=PHONE_UTTERANCE, number=PHONE)
        self.assertEqual(harness.manager.state.get("account_name"), "Jordan")
        await harness.invoke_tool("check_passcode", utterance=CODE, code=CODE)
        self.assertEqual(harness.last_node_name(), "help")

    async def test_billing_third_account_miss_to_goodbye(self):
        harness = TestHarness(billing_flow)
        for _ in range(3):
            await harness.invoke_tool("find_account", utterance="nope", number="0000000000")
        self.assertEqual(harness.last_node_name(), "end_goodbye")
        self.assertIn("Thanks for calling. Goodbye.", harness.all_spoken())

    async def test_billing_refund_workflow_returns_to_help(self):
        harness = TestHarness(billing_flow, workflow_port=FakeBillingWorkflow())
        await harness.invoke_tool("find_account", utterance=PHONE_UTTERANCE, number=PHONE)
        await harness.invoke_tool("check_passcode", utterance=CODE, code=CODE)
        await harness.invoke_handoff("start_refund", request="I was charged twice")
        node = harness.manager.nodes[-1]
        schema = next(item for item in node["functions"] if item.name == "answer_step")
        await schema.handler({"accepted": True}, harness.manager)
        self.assertEqual(harness.last_node_name(), "help")
        self.assertIn("Your refund ships soon.", harness.all_spoken())

    async def test_billing_idle_prompt(self):
        harness = TestHarness(billing_flow)
        await harness.idle_prompt()
        self.assertEqual(harness.last_spoken(), "Are you still there?")

    async def test_billing_end_call_silent(self):
        harness = TestHarness(billing_flow)
        await harness.invoke_handoff("end_call")
        self.assertEqual(harness.last_node_name(), "end_silent")
        self.assertNotIn("Thanks for calling", harness.all_spoken())

    async def test_billing_state_survives_between_tool_calls(self):
        harness = TestHarness(billing_flow)
        await harness.invoke_tool("find_account", utterance=PHONE_UTTERANCE, number=PHONE)
        model = billing_flow.state_type.model_validate(harness.manager.state)
        self.assertEqual(model.account_name, "Jordan")
        _, nxt = await harness.invoke_tool("check_passcode", utterance=CODE, code=CODE)
        self.assertIs(nxt, NO_RESPONSE)
        self.assertEqual(harness.last_node_name(), "help")


if __name__ == "__main__":
    unittest.main()