CREATE TABLE IF NOT EXISTS report_writer_run (
    namespace_id text NOT NULL,
    run_id text NOT NULL,
    input_hash text NOT NULL,
    status text NOT NULL CHECK (status IN ('running', 'failed', 'ready')),
    snapshot json,
    error_class text,
    created_at timestamptz NOT NULL DEFAULT now(),
    updated_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (namespace_id, run_id),
    CHECK ((status = 'ready') = (snapshot IS NOT NULL))
);

ALTER TABLE report_writer_run ADD COLUMN IF NOT EXISTS chapter_ids json NOT NULL DEFAULT '[]'::json;

CREATE TABLE IF NOT EXISTS report_writer_chapter (
    namespace_id text NOT NULL,
    run_id text NOT NULL,
    chapter_id text NOT NULL,
    status text NOT NULL CHECK (status IN ('running', 'blocked', 'failed', 'skipped', 'succeeded')),
    attempts integer NOT NULL DEFAULT 0 CHECK (attempts >= 0),
    result json,
    evidence json,
    error_class text,
    updated_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (namespace_id, run_id, chapter_id),
    FOREIGN KEY (namespace_id, run_id) REFERENCES report_writer_run (namespace_id, run_id)
        ON DELETE CASCADE,
    CHECK ((status = 'succeeded') = (result IS NOT NULL))
);

CREATE TABLE IF NOT EXISTS report_writer_deleted_namespace (
    namespace_id text PRIMARY KEY,
    deleted_at timestamptz NOT NULL DEFAULT now()
);

CREATE TABLE IF NOT EXISTS report_session_state (
    scope_id text NOT NULL,
    state_key text NOT NULL,
    payload json NOT NULL CHECK (json_typeof(payload) = 'object'),
    updated_at timestamptz NOT NULL DEFAULT now(),
    PRIMARY KEY (scope_id, state_key)
);
