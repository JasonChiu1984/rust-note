package main

import (
	"database/sql"
	"fmt"
	"os"
	"strconv"

	_ "github.com/mattn/go-sqlite3"
)

func check(err error) {
	if err != nil {
		panic(err)
	}
}

func hold(db *sql.DB, qty int) string {
	tx, err := db.Begin()
	check(err)
	defer func() {
		if err := tx.Rollback(); err != sql.ErrTxDone {
			check(err)
		}
	}()
	for _, item := range []struct {
		sku string
		n   int
	}{{"A", 3}, {"B", qty}} {
		res, err := tx.Exec("UPDATE stock SET a=a-?, h=h+? WHERE sku=? AND a>=?", item.n, item.n, item.sku, item.n)
		check(err)
		count, err := res.RowsAffected()
		check(err)
		if count == 0 {
			return "shortage"
		}
	}
	check(tx.Commit())
	return "held"
}

func main() {
	if len(os.Args) != 2 || len(os.Args[1]) != 1 {
		panic("expected 1..9")
	}
	qty, err := strconv.Atoi(os.Args[1])
	check(err)
	if qty < 1 {
		panic("expected 1..9")
	}
	db, err := sql.Open("sqlite3", ":memory:")
	check(err)
	defer func() { check(db.Close()) }()
	db.SetMaxOpenConns(1)
	_, err = db.Exec("CREATE TABLE stock(sku TEXT PRIMARY KEY, a INTEGER, h INTEGER)")
	check(err)
	_, err = db.Exec("INSERT INTO stock VALUES ('A',5,0),('B',4,0)")
	check(err)
	state := hold(db, qty)
	var a, b int
	check(db.QueryRow("SELECT x.a, y.a FROM stock x, stock y WHERE x.sku='A' AND y.sku='B'").Scan(&a, &b))
	fmt.Println(state, a, b)
}
