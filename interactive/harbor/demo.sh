#!/bin/sh
# 在另一個終端機先啟動服務，使用空白資料庫。
set -eu
base=http://127.0.0.1:3100
request() {
  curl -fsS -X "$1" -H 'Content-Type: application/json' \
    -d "$3" "$base/$2"
  printf '\n'
}
request PUT receipts/R1 '{"sku":"A","qty":10}'
request PUT receipts/R2 '{"sku":"B","qty":5}'
order='{"id":"O1","ttl":300,"lines":[{"sku":"B","qty":1},{"sku":"A","qty":3}]}'
request POST orders "$order"
request POST orders "$order"
request POST orders/O1/confirm '{}'
curl -fsS "$base/stock/A"
printf '\n'
curl -fsS "$base/events/0"
printf '\n'
