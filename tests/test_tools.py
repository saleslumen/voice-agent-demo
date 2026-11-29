import unittest
from unittest.mock import MagicMock

from saleslumen.cx.flow.context import CallContext
from tools import BillingState, VerifyOutcome, check_passcode, find_account


class ToolsTest(unittest.IsolatedAsyncioTestCase):
    async def test_find_account_sets_name(self):
        state = BillingState()
        ctx = CallContext(state, "five five five zero one zero two zero zero zero", "call-1")
        result = await find_account(ctx, "5550102000")
        self.assertEqual(result.data["status"], "found")
        self.assertEqual(state.account_name, "Jordan")

    async def test_check_passcode_verified(self):
        state = BillingState(account_name="Jordan")
        ctx = CallContext(state, "one two three", "call-1")
        result = await check_passcode(ctx, "123")
        self.assertEqual(result.outcome, VerifyOutcome.verified)


if __name__ == "__main__":
    unittest.main()