-- Flight Sniper schema. Applied on every save; all statements are idempotent.

CREATE TABLE IF NOT EXISTS searches (
    id           bigserial PRIMARY KEY,
    scraped_at   timestamptz NOT NULL DEFAULT now(),
    trip_type    text NOT NULL CHECK (trip_type IN ('one_way', 'round_trip')),
    origin       text NOT NULL,
    destination  text NOT NULL,
    depart_date  date NOT NULL,
    return_date  date,
    currency     text NOT NULL,
    search_url   text NOT NULL,
    options      jsonb NOT NULL DEFAULT '{}'::jsonb,
    CHECK (origin <> destination)
);

CREATE INDEX IF NOT EXISTS searches_route_idx ON searches (origin, destination, depart_date, scraped_at);

CREATE TABLE IF NOT EXISTS flights (
    id                bigserial PRIMARY KEY,
    search_id         bigint NOT NULL REFERENCES searches(id) ON DELETE CASCADE,
    position          int NOT NULL,
    price             int,
    duration_minutes  int,
    stops             int,
    dep_airport       text,
    dep_at            timestamp,
    arr_airport       text,
    arr_at            timestamp,
    co2_kg            int,
    co2_typical_kg    int,
    co2_level         text,
    UNIQUE (search_id, position)
);

CREATE INDEX IF NOT EXISTS flights_search_idx ON flights (search_id);

CREATE TABLE IF NOT EXISTS flight_segments (
    id                bigserial PRIMARY KEY,
    flight_id         bigint NOT NULL REFERENCES flights(id) ON DELETE CASCADE,
    position          int NOT NULL,
    flight_number     text,
    airline_code      text,
    operated_by       text,
    dep_airport       text,
    dep_at            timestamp,
    arr_airport       text,
    arr_at            timestamp,
    duration_minutes  int,
    aircraft          text,
    is_overnight      boolean,
    is_often_delayed  boolean,
    is_canceled       boolean,
    UNIQUE (flight_id, position)
);

CREATE TABLE IF NOT EXISTS layovers (
    flight_id         bigint NOT NULL REFERENCES flights(id) ON DELETE CASCADE,
    position          int NOT NULL,
    airport           text,
    duration_minutes  int,
    PRIMARY KEY (flight_id, position)
);

CREATE TABLE IF NOT EXISTS price_insights (
    search_id                bigint PRIMARY KEY REFERENCES searches(id) ON DELETE CASCADE,
    lowest_price             int,
    price_level              text,
    typical_price            int,
    typical_low              int,
    typical_high             int,
    difference_from_typical  int
);

-- Google's price history is per route and date pair, so each day is stored once and updated in place.
CREATE TABLE IF NOT EXISTS price_history (
    origin         text NOT NULL,
    destination    text NOT NULL,
    depart_date    date NOT NULL,
    return_date    date,
    observed_date  date NOT NULL,
    price          int NOT NULL,
    UNIQUE NULLS NOT DISTINCT (origin, destination, depart_date, return_date, observed_date)
);

CREATE TABLE IF NOT EXISTS date_grid_prices (
    search_id       bigint NOT NULL REFERENCES searches(id) ON DELETE CASCADE,
    departure_date  date NOT NULL,
    return_date     date,
    price           int,
    price_level     text,
    UNIQUE NULLS NOT DISTINCT (search_id, departure_date, return_date)
);
