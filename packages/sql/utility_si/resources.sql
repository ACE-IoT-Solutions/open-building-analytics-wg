-- New SI typed relations: PostgreSQL retains its timestamp/float8 domain.
CREATE TEMP TABLE utility_si_history(timestamp_utc timestamptz, energy_j float8, power_w float8);
CREATE TEMP TABLE utility_si_interval(timestamp_utc timestamptz, energy_j float8);
CREATE TEMP TABLE utility_si_monthly(billing_period text, energy_j float8);
