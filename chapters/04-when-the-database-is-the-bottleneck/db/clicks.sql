SELECT setseed(0.42);

INSERT INTO clicks (link_id, clicked_at)
SELECT 1 + floor(random() * 10000)::bigint,
       now() - random() * interval '30 days'
FROM generate_series(1, 5000000);

ANALYZE clicks;
