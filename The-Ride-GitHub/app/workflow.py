"""Diagrid/Dapr orchestration. All network and model I/O lives in activities."""
from datetime import timedelta
import json
from dapr.ext.workflow import RetryPolicy
from . import providers


def memory_activity(ctx, data):
    return providers.memory(data)


def director_activity(ctx, data):
    return providers.director(data)


def review_activity(ctx, data):
    return providers.review(data)


def commit_activity(ctx, data):
    return providers.commit(data)


def timeout_probe_activity(ctx, data):
    # Intentional fault; the orchestrator catches it and persists a retry timer.
    raise TimeoutError('Injected tool timeout: no provider was called')


ACTIVITIES = [memory_activity, director_activity, review_activity,
              commit_activity, timeout_probe_activity]


def journey_workflow(ctx, data):
    retry = RetryPolicy(first_retry_interval=timedelta(seconds=2),
                        max_number_of_attempts=3, backoff_coefficient=2,
                        max_retry_interval=timedelta(seconds=10))
    done = []
    challenge = None
    events = []

    def status(stage, **extra):
        ctx.set_custom_status(json.dumps({'stage': stage, 'done': list(done),
                               'challenge': challenge, 'events': list(events), **extra}))

    try:
        status('memory')
        memory = yield ctx.call_activity(memory_activity, input=data, retry_policy=retry)
        done.append('memory')
        status('director')
        if data.get('fault') == 'timeout_once':
            try:
                yield ctx.call_activity(timeout_probe_activity, input={})
            except Exception:
                events.append('Injected timeout; durable retry timer: 2 seconds')
                status('director', retrying=True)
                yield ctx.create_timer(timedelta(seconds=2))
        challenge = yield ctx.call_activity(director_activity,
            input={**data, 'memory': memory}, retry_policy=retry)
        done.append('director')
        status('review')
        challenge = yield ctx.call_activity(review_activity,
            input={**data, 'challenge': challenge}, retry_policy=retry)
        done.append('review')
        status('approval')
        decision = yield ctx.wait_for_external_event('player_decision')
        done.append('approval')
        if decision.get('approved') is not True:
            status('declined')
            return {'declined': True}
        status('commit')
        receipt = yield ctx.call_activity(commit_activity,
            input={**data, 'challenge': challenge}, retry_policy=retry)
        done.append('commit')
        status('completed', receipt=receipt)
        return receipt
    except Exception:
        status('failed', error='Activity failed after retries. Check worker logs.')
        raise
