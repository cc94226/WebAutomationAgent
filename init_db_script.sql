CREATE TABLE public.graph_configs (
    id SERIAL PRIMARY KEY,
    version VARCHAR(255) NOT NULL,
    use_case VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    agent_workflow JSONB NOT NULL
);

CREATE TABLE public.human_feedback_evaluation (
    sessionId TEXT,
    version VARCHAR(255) NOT NULL,
    use_case VARCHAR(255) NOT NULL,
    history JSONB NOT NULL,
    output TEXT,
    evaluation TEXT
);

CREATE TABLE public.trigger_record (
    sessionId TEXT,
    use_case TEXT,
    request_payload JSONB,
    status TEXT,
    created_time timestamp,
    updated_time timestamp);


CREATE TABLE IF NOT EXISTS checkpoints (
        thread_id TEXT NOT NULL,
        thread_ts TEXT NOT NULL,
        parent_ts TEXT,
        checkpoint BYTEA NOT NULL,
        metadata BYTEA NOT NULL,
        PRIMARY KEY (thread_id, thread_ts)
    );

CREATE TABLE IF NOT EXISTS writes (
        thread_id TEXT NOT NULL,
        thread_ts TEXT NOT NULL,
        task_id TEXT NOT NULL,
        idx INTEGER NOT NULL,
        channel TEXT NOT NULL,
        value BYTEA,
        PRIMARY KEY (thread_id, thread_ts, task_id, idx)
    );

