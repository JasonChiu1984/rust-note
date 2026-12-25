-- 從收貨單與訂單重建每一筆應有的異動，再與帳面和實際流水核對。
WITH lines AS (
    SELECT o.id, o.status, j.value ->> '$.sku' AS sku, j.value ->> '$.qty' AS qty
    FROM orders AS o, json_each(o.request,'$.lines') AS j
), expected(reference,kind,sku,da,dh,ds) AS (
    SELECT id,'receive',sku,qty,0,0 FROM receipts
    UNION ALL SELECT id,'held',sku,-qty,qty,0 FROM lines
    UNION ALL SELECT id,'confirmed',sku,0,-qty,qty FROM lines WHERE status='confirmed'
    UNION ALL SELECT id,status,sku,qty,-qty,0 FROM lines WHERE status IN ('cancelled','expired')
), actual AS (
    SELECT reference,kind,sku,da,dh,ds FROM ledger
), missing AS (
    SELECT * FROM expected EXCEPT SELECT * FROM actual
), extra AS (
    SELECT * FROM actual EXCEPT SELECT * FROM expected
)
SELECT s.sku FROM stock s LEFT JOIN ledger l ON s.sku=l.sku
GROUP BY s.sku HAVING s.available!=COALESCE(SUM(l.da),0)
    OR s.held!=COALESCE(SUM(l.dh),0) OR s.sold!=COALESCE(SUM(l.ds),0)
UNION SELECT l.sku FROM ledger l LEFT JOIN stock s ON l.sku=s.sku WHERE s.sku IS NULL
UNION SELECT sku FROM missing
UNION SELECT sku FROM extra
ORDER BY 1
