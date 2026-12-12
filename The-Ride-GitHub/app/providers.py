"""Real integrations. Preview providers are explicitly selected, never silent fallbacks."""
import json
import os
import time
from contextlib import contextmanager
from pathlib import Path
from .models import Challenge

# Use the OS certificate trust store, including trusted network intermediaries.
# Certificate verification remains enabled.
if os.getenv('USE_SYSTEM_TRUST_STORE', '1') == '1':
    import truststore
    truststore.inject_into_ssl()

os.environ.setdefault('CREWAI_STORAGE_DIR', str(Path(__file__).resolve().parent.parent / '.data' / 'crewai'))
os.environ.setdefault('CREWAI_TELEMETRY_DISABLED', 'true')
os.environ.setdefault('CREWAI_TRACING_ENABLED', 'false')
os.environ.setdefault('OTEL_SDK_DISABLED', 'true')


def graph_enabled():
    return os.getenv('MEMORY_PROVIDER', 'neo4j' if os.getenv('PROVIDERS') == 'live' else 'preview') == 'neo4j'


def model_enabled():
    return os.getenv('MODEL_PROVIDER', 'crewai' if os.getenv('PROVIDERS') == 'live' else 'preview') == 'crewai'


@contextmanager
def graph():
    from neo4j import GraphDatabase
    uri = os.environ['NEO4J_URI']
    with GraphDatabase.driver(uri, auth=(os.getenv('NEO4J_USERNAME', 'neo4j'),
                                        os.environ['NEO4J_PASSWORD']),
                              connection_timeout=10, max_transaction_retry_time=15) as driver:
        yield driver


def query(driver, cypher, **params):
    return driver.execute_query(cypher, parameters_=params,
                                database_=os.getenv('NEO4J_DATABASE', 'neo4j'))


def init_graph():
    with graph() as driver:
        driver.verify_connectivity()
        for label in ('Rider', 'Journey', 'Challenge', 'Receipt'):
            query(driver, f'CREATE CONSTRAINT IF NOT EXISTS FOR (n:{label}) REQUIRE n.id IS UNIQUE')


def memory(data):
    if not graph_enabled():
        return {'previous': [], 'provider': 'local preview'}
    with graph() as driver:
        rows, _, _ = query(driver, '''
            MATCH (p:Rider {id:$owner})-[:TOOK]->(j:Journey)-[:ACCEPTED]->(c:Challenge)
            RETURN c.title AS title, c.pace AS pace, j.chapter AS chapter
            ORDER BY j.created DESC LIMIT 5''', owner=data['owner'])
        return {'previous': [r.data() for r in rows], 'provider': 'Neo4j'}


def crew_task(role, goal, prompt):
    from crewai import Agent, Task, Crew, LLM, Process
    # Nasiko's OpenAI-compatible gateway can replace the direct model endpoint.
    llm = LLM(model=os.getenv('LLM_MODEL', 'openai/gpt-4o-mini'),
              api_key=os.environ['OPENAI_API_KEY'],
              base_url=os.getenv('OPENAI_BASE_URL', 'https://api.openai.com/v1'),
              timeout=45, max_retries=0, temperature=0.3)
    agent = Agent(role=role, goal=goal,
                  backstory='You design a kind, small-scale fictional journey game.',
                  llm=llm, allow_delegation=False, max_iter=3, verbose=False)
    task = Task(description=prompt, expected_output='A valid Challenge JSON object.',
                output_pydantic=Challenge, agent=agent)
    result = Crew(agents=[agent], tasks=[task], process=Process.sequential,
                  verbose=False, memory=False).kickoff()
    if result.pydantic:
        return Challenge.model_validate(result.pydantic.model_dump()).model_dump()
    return Challenge.model_validate_json(result.raw).model_dump()


def director(data):
    if data.get('fault') == 'slow':
        time.sleep(float(os.getenv('SLOW_SECONDS', '12')))
    s = data['snapshot']
    if not model_enabled():
        time.sleep(float(os.getenv('PREVIEW_STEP_SECONDS', '1.2')))
        gentle = s['fuel'] < 45 or s['failures'] > 1
        return Challenge(title='Leave a little room for the next chapter' if gentle else 'Follow the light to the next station',
                         narrative='This station remembers how far you have come. Set off when you are ready.',
                         objective='Reach the next checkpoint and look for supply pickups on the way.',
                         pace='gentle' if gentle else 'steady',
                         fuel_bonus=18 if gentle else 8).model_dump()
    prompt = ('Create one short English challenge for the existing rollercoaster game. '
              'Only mechanics supported: move to next checkpoint, collect fuel, gentle or steady pace. '
              'No diagnosis or medical advice. fuel_bonus 0..20. Use the journey history to avoid repetition. '
              + json.dumps({'snapshot': s, 'memory': data['memory']}, ensure_ascii=False))
    return crew_task('Journey director', 'Make the next station achievable and interesting.', prompt)


def review(data):
    if not model_enabled():
        time.sleep(float(os.getenv('PREVIEW_STEP_SECONDS', '1.2')))
        return Challenge.model_validate(data['challenge']).model_dump()
    prompt = ('Review and refine this game challenge. Preserve only implemented mechanics: '
              'next checkpoint, fuel pickups, pace gentle/steady, bonus 0..20. '
              'Keep English language, no clinical claims or advice. Return the corrected Challenge. '
              + json.dumps(data['challenge'], ensure_ascii=False))
    return crew_task('Playability reviewer', 'Keep the director proposal playable and supportive.', prompt)


def commit(data):
    receipt = {'id': data['id'] + ':accepted', 'challenge': data['challenge'],
               'snapshot': data['snapshot']}
    if not graph_enabled():
        return receipt
    c = Challenge.model_validate(data['challenge']).model_dump()
    # Single atomic transaction + unique constraints: retried activity cannot award twice.
    with graph() as driver:
        query(driver, '''
            MERGE (p:Rider {id:$owner})
            MERGE (j:Journey {id:$id})
            ON CREATE SET j.created=datetime(), j.chapter=$chapter, j.checkpoint=$checkpoint
            MERGE (c:Challenge {id:$id})
            ON CREATE SET c.title=$title, c.pace=$pace, c.fuel_bonus=$bonus
            MERGE (r:Receipt {id:$receipt})
            ON CREATE SET r.created=datetime(), r.bonus=$bonus
            MERGE (p)-[:TOOK]->(j)
            MERGE (j)-[:ACCEPTED]->(c)
            MERGE (j)-[:HAS_RECEIPT]->(r)''', owner=data['owner'], id=data['id'],
              chapter=data['snapshot']['chapter'], checkpoint=data['snapshot']['checkpoint'],
              title=c['title'], pace=c['pace'], bonus=c['fuel_bonus'], receipt=receipt['id'])
    return receipt
