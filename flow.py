from pathlib import Path

from tools import BillingState, VerifyOutcome, check_passcode, find_account
from saleslumen.cx import Agent, End, Flow, Handoff, HandoffArg, Idle, Skill, Workflow

ROLE = (
    "You are the voice on a short Saleslumen demo. You speak in one or two short sentences, "
    "in plain words, and you spell numbers as words.\n\n"
    "A workflow result is only what a workflow line said. Agreeing to a question is not the result."
)
VERIFY_PROMPT = (
    "You are verifying the caller. Ask for the phone number on the account. When the caller gives a number, "
    "call find_account before any other words. Each time the caller says a code, including the same code a second "
    "or third time, call check_passcode before any other words. Do not say you missed it, and do not say it matched "
    "or failed, until that call returns. If the caller asks something a skill covers, call skill before you answer. "
    "If find_account says the account is not found and the caller will not give another number, call end_call. "
    "If they say that is it, goodbye, or they are done, say goodbye and call end_call in that same reply. "
    "Do not call end_call because a code was wrong unless check_passcode returned refused. "
    "Do not say they are verified unless the tool says verified. Do not invent a code."
)
HELP_PROMPT = (
    "You help with one granted workflow. When they say what they need, call start_refund with their words as request "
    "before any other words. Do not ask a follow-up before that call. Use skill when the caller asks something a skill "
    "covers. When they are done, say goodbye and call end_call in that same reply."
)
SALESLUMEN_SKILL = Skill(
    name="saleslumen",
    description="Use when the caller asks what Saleslumen is.",
    body=(
        "Saleslumen helps teams run sales outreach and automate the work around it. Answer conversationally in one "
        "short sentence, then stop. Do not define terms. Do not list categories. Do not offer anything. "
        "Do not go back to the refund."
    ),
)
_BASE = Path(__file__).resolve().parent
_REFUND_REVISION = _BASE / "workflows" / "refund" / "revision.json"
end_silent = End(name="end_silent")
end_goodbye = End(name="end_goodbye", say="Thanks for calling. Goodbye.", barge_in=False)
refund_workflow = Workflow(
    name="refund_workflow",
    workflow_id_env="SALESLUMEN_WORKFLOW_ID",
    input_arg="request",
    revision_path=_REFUND_REVISION,
)
help = Agent(
    name="help",
    prompt=HELP_PROMPT,
    handoffs=(
        Handoff(
            name="start_refund",
            to=refund_workflow,
            when="Caller states what they need.",
            args=(HandoffArg(name="request", type="string"),),
        ),
    ),
)
refund_workflow.on_succeeded = help
refund_workflow.on_failed = help
verify = Agent(
    name="verify",
    prompt=VERIFY_PROMPT,
    say="Hi, thanks for calling Saleslumen. What is the phone number on your account?",
    first_speaker="caller",
    tools=(find_account, check_passcode),
    routes={VerifyOutcome.verified: help, VerifyOutcome.refused: end_goodbye},
)
flow = Flow(
    entry=verify,
    system_prompt=ROLE,
    state_type=BillingState,
    global_skills=(SALESLUMEN_SKILL,),
    global_handoffs=(Handoff(name="end_call", to=end_silent, when="Caller is done or says goodbye."),),
    idle=Idle(timeout_secs=8, prompts=("Are you still there?",), then=end_goodbye),
)