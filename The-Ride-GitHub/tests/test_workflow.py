"""Real SDK registration + deterministic workflow control-flow tests (no cloud)."""
import json
from dapr.ext.workflow import WorkflowRuntime
from app.workflow import journey_workflow, ACTIVITIES


class Context:
    def __init__(self):self.statuses=[]
    def set_custom_status(self,s):self.statuses.append(json.loads(s))
    def call_activity(self,fn,input,retry_policy=None):return ('activity',fn.__name__,input)
    def wait_for_external_event(self,name):return ('event',name)
    def create_timer(self,delta):return ('timer',delta.total_seconds())


def test_sdk_registers_all_steps():
    runtime=WorkflowRuntime()
    runtime.register_workflow(journey_workflow)
    for fn in ACTIVITIES:runtime.register_activity(fn)


def test_timeout_uses_durable_timer_and_requires_human_before_commit():
    ctx=Context();gen=journey_workflow(ctx,{'id':'workflow-test','fault':'timeout_once'})
    assert next(gen)[1]=='memory_activity'
    assert gen.send({'previous':[]})[1]=='timeout_probe_activity'
    assert gen.throw(TimeoutError())==('timer',2.0)
    assert gen.send(None)[1]=='director_activity'
    proposal={'title':'x'}
    assert gen.send(proposal)[1]=='review_activity'
    assert gen.send(proposal)==('event','player_decision')
    assert ctx.statuses[-1]['stage']=='approval'
    assert gen.send({'approved':True})[1]=='commit_activity'
    try:gen.send({'id':'one-receipt'})
    except StopIteration as done:assert done.value=={'id':'one-receipt'}
    assert ctx.statuses[-1]['stage']=='completed'


def test_decline_never_commits():
    ctx=Context();gen=journey_workflow(ctx,{'fault':'none'})
    next(gen);gen.send({});gen.send({});gen.send({})
    try:gen.send({'approved':False})
    except StopIteration as done:assert done.value=={'declined':True}
    assert ctx.statuses[-1]['stage']=='declined'
