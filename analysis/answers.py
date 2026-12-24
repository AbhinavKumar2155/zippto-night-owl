# Queries use the SQLite database produced by build.py.
QUERIES = [
("Delivered orders, all 16 weeks", "SELECT COUNT(*) AS delivered FROM orders"),
("Net GMV by city (INR)", """SELECT RANK() OVER (ORDER BY SUM(gmv-refund) DESC) AS rank, city,
 ROUND(SUM(gmv-refund),2) AS net_gmv FROM post GROUP BY city ORDER BY rank"""),
("Night share (%)", "SELECT ROUND(100.0*AVG(band='Night'),4) AS night_pct FROM post"),
("AOV (INR)", "SELECT band, ROUND(AVG(gmv),2) AS aov FROM post GROUP BY band"),
("On-time deliveries (%)", "SELECT band, ROUND(100.0*AVG(ontime),4) AS ontime_pct FROM post GROUP BY band"),
("Contribution per order (INR)", "SELECT band, ROUND(SUM(cm)/SUM(n),2) AS cm_per_order FROM ledger GROUP BY band"),
("Lowest night contribution per order (INR)", """SELECT city, ROUND(SUM(cm)/SUM(n),2) AS cm_per_order
 FROM ledger WHERE band='Night' GROUP BY city ORDER BY SUM(cm)/SUM(n) LIMIT 1"""),
("Repeat night customers (%)", """SELECT ROUND(100.0*AVG(n>=2),4) AS repeat_pct FROM
 (SELECT customer_id, COUNT(*) AS n FROM post WHERE band='Night' GROUP BY customer_id)"""),
("Refunded share of GMV (%)", "SELECT band, ROUND(100.0*SUM(refund)/SUM(gmv),4) AS refund_pct FROM post GROUP BY band"),
("Duplicate rows removed", "SELECT COUNT(*)-COUNT(DISTINCT order_id) AS duplicates FROM raw"),
("Raw UTC rows", "SELECT COUNT(*) AS utc_rows FROM raw WHERE created_at LIKE '%Z'"),
("Night orders per assigned user and relative lift (%)", """WITH rates AS (
 SELECT a.experiment_group, 1.0*COUNT(p.order_id)/COUNT(DISTINCT a.customer_id) AS rate
 FROM assignment a LEFT JOIN post p ON a.customer_id=p.customer_id AND p.band='Night'
 GROUP BY a.experiment_group), pivoted AS (
 SELECT MAX(CASE WHEN experiment_group='control' THEN rate END) AS control,
 MAX(CASE WHEN experiment_group='free_delivery' THEN rate END) AS free_delivery FROM rates)
 SELECT ROUND(control,6) AS control, ROUND(free_delivery,6) AS free_delivery,
 ROUND(100*(free_delivery/control-1),4) AS lift_pct FROM pivoted""")
]
