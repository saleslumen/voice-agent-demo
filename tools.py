from enum import StrEnum

from pydantic import BaseModel

import account, passcode
from saleslumen.cx import CallContext, ToolOutput


class BillingState(BaseModel):
    account_name: str = ""
    account_misses: int = 0
    passcode_attempts: int = 0


class VerifyOutcome(StrEnum):
    verified = "verified"
    refused = "refused"


async def find_account(ctx: CallContext[BillingState], number: str) -> ToolOutput[VerifyOutcome]:
    """Look up the account for the caller's phone number."""
    heard = ctx.last_user_utterance
    if not passcode.contains_digits(heard, number):
        misses = ctx.state.account_misses + 1
        ctx.state.account_misses = misses
        if misses >= 3:
            return ToolOutput(data={"status": "refused"}, outcome=VerifyOutcome.refused)
        return ToolOutput(data={"status": "not_found"}, outcome=None)
    name = account.find(number)
    if name is None:
        misses = ctx.state.account_misses + 1
        ctx.state.account_misses = misses
        if misses >= 3:
            return ToolOutput(data={"status": "refused"}, outcome=VerifyOutcome.refused)
        return ToolOutput(data={"status": "not_found"}, outcome=None)
    ctx.state.account_name = name
    return ToolOutput(data={"status": "found", "name": name}, outcome=None)


async def check_passcode(ctx: CallContext[BillingState], code: str) -> ToolOutput[VerifyOutcome]:
    """Check the verification code against what the caller said aloud."""
    if not ctx.state.account_name:
        return ToolOutput(data={"status": "not_ready"}, outcome=None)
    heard = ctx.last_user_utterance
    if passcode.attempt(code, heard):
        return ToolOutput(data={"status": "verified"}, outcome=VerifyOutcome.verified)
    attempts = ctx.state.passcode_attempts + 1
    ctx.state.passcode_attempts = attempts
    if attempts >= 3:
        return ToolOutput(data={"status": "refused"}, outcome=VerifyOutcome.refused)
    return ToolOutput(data={"status": "mismatch", "attempts": attempts}, outcome=None)