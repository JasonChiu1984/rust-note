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

func main() {
	n, err := strconv.ParseInt(os.Args[1], 10, 64)
	check(err)
	db, err := sql.Open("sqlite3", ":memory:?_foreign_keys=on&_txlock=immediate")
	check(err)
	defer db.Close()
	db.SetMaxOpenConns(1)
	schema, err := os.ReadFile("../src/schema.sql")
	check(err)
	_, err = db.Exec(string(schema))
	check(err)
	tx, err := db.Begin()
	check(err)
	defer tx.Rollback()
	_, err = tx.Exec("INSERT INTO stock VALUES('A',?,0,0)", n)
	check(err)
	if n > 5 {
		check(tx.Rollback())
	} else {
		_, err = tx.Exec("INSERT INTO receipts VALUES('r','A',?)", n)
		check(err)
		check(tx.Commit())
	}
	var stocks, docs int
	check(db.QueryRow("SELECT COUNT(*) FROM stock").Scan(&stocks))
	check(db.QueryRow("SELECT COUNT(*) FROM receipts").Scan(&docs))
	fmt.Println(stocks, docs)
}
