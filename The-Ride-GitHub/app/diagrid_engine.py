import json
from dapr.ext.workflow import WorkflowRuntime, DaprWorkflowClient
from .workflow import journey_workflow, ACTIVITIES


def decode(value, fallback=None):
    return json.loads(value) if value else fallback


class DiagridEngine:
    def __init__(self):
        self.runtime = WorkflowRuntime()
        self.runtime.register_workflow(journey_workflow)
        for activity in ACTIVITIES:
            self.runtime.register_activity(activity)
        self.runtime.start()
        self.client = DaprWorkflowClient()

    def get(self, id):
        state = self.client.get_workflow_state(instance_id=id)
        if not state:
            return None
        custom = decode(state.serialized_custom_status, {})
        run = {'id': id, 'input': decode(state.serialized_input, {}),
               'stage': 'memory', 'done': [], 'events': [], **custom,
               'runtime_status': str(state.runtime_status)}
        if 'FAILED' in str(state.runtime_status):
            run.update(stage='failed', error='Diagrid activity failed. See worker logs.')
        if 'TERMINATED' in str(state.runtime_status):
            run.update(stage='failed', error='Workflow was terminated.')
        return run

    def start(self, data):
        old = self.get(data['id'])
        if old:
            return old
        self.client.schedule_new_workflow(workflow=journey_workflow,
                                         input=data, instance_id=data['id'])
        return {'id': data['id'], 'input': data, 'stage': 'memory', 'done': [], 'events': []}

    def decision(self, id, approved):
        run = self.get(id)
        if run['stage'] == 'approval':
            self.client.raise_workflow_event(instance_id=id, event_name='player_decision',
                                             data={'approved': approved})
        return run

    def close(self):
        self.runtime.shutdown()
