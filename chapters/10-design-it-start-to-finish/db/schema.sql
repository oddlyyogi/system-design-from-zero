CREATE TABLE clicks (
    id         bigint GENERATED ALWAYS AS IDENTITY,
    link_id    bigint NOT NULL,
    clicked_at timestamptz NOT NULL DEFAULT now(),
    event_id   uuid NOT NULL DEFAULT gen_random_uuid(),
    PRIMARY KEY (link_id, id),
    UNIQUE (link_id, event_id)
) PARTITION BY HASH (link_id);

CREATE TABLE clicks_0 PARTITION OF clicks
    FOR VALUES WITH (MODULUS 4, REMAINDER 0);
CREATE TABLE clicks_1 PARTITION OF clicks
    FOR VALUES WITH (MODULUS 4, REMAINDER 1);
CREATE TABLE clicks_2 PARTITION OF clicks
    FOR VALUES WITH (MODULUS 4, REMAINDER 2);
CREATE TABLE clicks_3 PARTITION OF clicks
    FOR VALUES WITH (MODULUS 4, REMAINDER 3);

CREATE INDEX clicks_link_time ON clicks (link_id, clicked_at);
