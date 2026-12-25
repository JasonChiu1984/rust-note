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
	if n > 0 {
		_, err = db.Exec("INSERT INTO stock VALUES('A',10,0,0)")
		check(err)
		_, err = db.Exec("INSERT INTO receipts VALUES('r','A',10)")
		check(err)
		_, err = db.Exec("INSERT INTO ledger VALUES(?,'r','receive','A',10,0,0,100)", n)
		check(err)
	}
	script, err := os.ReadFile("../src/v2.sql")
	check(err)
	tx, err := db.Begin()
	check(err)
	defer tx.Rollback()
	_, err = tx.Exec(string(script))
	check(err)
	check(tx.Commit())
	var baseline int64
	check(db.QueryRow("SELECT COALESCE(MAX(seq),0) FROM commit_ends WHERE baseline=1").Scan(&baseline))
	fmt.Println(baseline)
}
