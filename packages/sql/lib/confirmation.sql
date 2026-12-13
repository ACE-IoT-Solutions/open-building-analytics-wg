-- Original OBA SQL, MIT. Nulls and false values both break a raw-true streak.
CREATE TEMP VIEW islands AS
SELECT *, SUM(CASE WHEN raw IS TRUE THEN 0 ELSE 1 END)
          OVER (PARTITION BY equipment_id ORDER BY t) AS island
FROM predicates;

CREATE TEMP VIEW timeline AS
SELECT equipment_id, timestamp_utc, sample_index, is_original, t, seconds, proof, raw,
       CASE WHEN raw IS NULL THEN CAST(NULL AS BOOLEAN)
            WHEN raw IS FALSE THEN FALSE
            ELSE t - MIN(CASE WHEN raw IS TRUE THEN t END) OVER (PARTITION BY equipment_id, segment, island) >= effective_confirmation_seconds
       END AS confirmed
FROM islands;

-- Teaching/API series contain original observations only; summary integrates all control events.
CREATE TEMP VIEW series AS SELECT * FROM timeline WHERE is_original;
