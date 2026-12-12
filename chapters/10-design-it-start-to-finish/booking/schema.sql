CREATE TABLE seats (
    id    int PRIMARY KEY,
    label text NOT NULL
);

INSERT INTO seats (id, label)
SELECT n, 'seat ' || n FROM generate_series(1, 100) AS n;

CREATE TABLE bookings (
    id        bigint GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    seat_id   int NOT NULL REFERENCES seats (id),
    user_name text NOT NULL,
    UNIQUE (seat_id)
);
