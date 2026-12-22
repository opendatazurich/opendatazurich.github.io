-- Windstaerke in Beaufort (0-12) aus der mittleren Windgeschwindigkeit (m/s) berechnen, WMO-Skala.
--
-- Tecson liefert in der Spalte "Umr. Beaufort" (meist) die Windgeschwindigkeit in m/s statt Beaufort.
-- Deshalb wird wind_force_avg_10min bei jedem Lauf fuer alle Zeilen neu berechnet.
-- Abgleich mit den Zeitraeumen, in denen Tecson korrekte Beaufort-Werte geliefert hat: 99.96% identisch.
UPDATE data SET wind_force_avg_10min = CASE
    WHEN wind_speed_avg_10min IS NULL OR wind_speed_avg_10min = '' THEN ''
    WHEN CAST(wind_speed_avg_10min AS REAL) < 0.3 THEN 0
    WHEN CAST(wind_speed_avg_10min AS REAL) < 1.6 THEN 1
    WHEN CAST(wind_speed_avg_10min AS REAL) < 3.4 THEN 2
    WHEN CAST(wind_speed_avg_10min AS REAL) < 5.5 THEN 3
    WHEN CAST(wind_speed_avg_10min AS REAL) < 8.0 THEN 4
    WHEN CAST(wind_speed_avg_10min AS REAL) < 10.8 THEN 5
    WHEN CAST(wind_speed_avg_10min AS REAL) < 13.9 THEN 6
    WHEN CAST(wind_speed_avg_10min AS REAL) < 17.2 THEN 7
    WHEN CAST(wind_speed_avg_10min AS REAL) < 20.8 THEN 8
    WHEN CAST(wind_speed_avg_10min AS REAL) < 24.5 THEN 9
    WHEN CAST(wind_speed_avg_10min AS REAL) < 28.5 THEN 10
    WHEN CAST(wind_speed_avg_10min AS REAL) < 32.7 THEN 11
    ELSE 12
END;
