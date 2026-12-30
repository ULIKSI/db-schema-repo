-- Five read-only MariaDB reports. See demo.sql for the fictional register
-- and its codes. Run each statement independently or run them all in order.

-- 1. How many cases arrived and how many decisions were made each year?
-- Each case contributes one filing event and at most one decision event.
WITH events AS (
    SELECT YEAR(Data_Aplikimit) AS event_year, 'filed' AS event_type
    FROM aplikantet
    WHERE Data_Aplikimit IS NOT NULL

    UNION ALL

    SELECT YEAR(Data_vendimit), Statusi
    FROM aplikantet
    WHERE Data_vendimit IS NOT NULL AND Statusi IN ('V', 'D')
)
SELECT event_year,
       SUM(event_type = 'filed') AS applications,
       SUM(event_type IN ('V', 'D')) AS decisions,
       SUM(event_type = 'V') AS verified,
       SUM(event_type = 'D') AS declined
FROM events
GROUP BY event_year
ORDER BY event_year;

-- 2. Which filing years still have open cases in this snapshot?
-- Annual applications minus decisions would mix different groups of cases.
SELECT YEAR(Data_Aplikimit) AS application_year,
       COUNT(*) AS pending,
       MIN(DATE(Data_Aplikimit)) AS oldest_filing
FROM aplikantet
WHERE Statusi = 'P' AND Data_vendimit IS NULL
GROUP BY YEAR(Data_Aplikimit)
ORDER BY application_year;

-- 3. How many calendar days elapsed from filing to decision?
-- ROLLUP calculates the overall mean from cases, not from rounded yearly means.
WITH elapsed AS (
    SELECT YEAR(Data_vendimit) AS decision_year,
           DATEDIFF(Data_vendimit, Data_Aplikimit) AS days_taken
    FROM aplikantet
    WHERE Statusi IN ('V', 'D')
      AND Data_vendimit >= Data_Aplikimit
),
timing AS (
    SELECT decision_year, COUNT(*) AS decisions,
           ROUND(AVG(days_taken), 2) AS mean_days,
           MIN(days_taken) AS min_days, MAX(days_taken) AS max_days
    FROM elapsed
    GROUP BY decision_year WITH ROLLUP
)
SELECT COALESCE(CAST(decision_year AS CHAR), 'All') AS decision_year,
       decisions, mean_days, min_days, max_days
FROM timing
ORDER BY timing.decision_year IS NULL, timing.decision_year;

-- 4. Of verified cases, how many documents have been collected?
-- A missing collection entry is distinct from an explicit No.
SELECT COUNT(*) AS verified,
       COUNT(CASE WHEN Terheqja = 'Y' THEN 1 END) AS collected,
       COUNT(CASE WHEN Terheqja = 'N' THEN 1 END) AS to_collect,
       COUNT(CASE WHEN NULLIF(TRIM(Terheqja), '') IS NULL THEN 1 END) AS unrecorded,
       ROUND(100.0 * COUNT(CASE WHEN Terheqja = 'Y' THEN 1 END)
             / NULLIF(COUNT(*), 0), 2) AS collected_pct
FROM aplikantet
WHERE Statusi = 'V' AND Data_vendimit IS NOT NULL;

-- 5. How do applications and outcomes vary by qualification?
SELECT CASE WHEN Grada = 'SEC' THEN 'Secondary' ELSE Grada END AS qualification,
       COUNT(*) AS applications,
       SUM(Statusi = 'V') AS verified,
       SUM(Statusi = 'D') AS declined,
       SUM(Statusi = 'P') AS pending
FROM aplikantet
GROUP BY Grada
ORDER BY applications DESC, qualification;
