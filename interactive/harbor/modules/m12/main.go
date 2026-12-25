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
	db, err := sql.Open("sqlite3", ":memory:?_foreign_keys=on")
	check(err)
	defer db.Close()
	db.SetMaxOpenConns(1)
	schema, err := os.ReadFile("../src/schema.sql")
	check(err)
	_, err = db.Exec(string(schema))
	check(err)
	_, err = db.Exec("INSERT INTO stock VALUES('A',10,0,0)")
	check(err)
	_, err = db.Exec("INSERT INTO receipts VALUES('r','A',?)", n)
	check(err)
	_, err = db.Exec("INSERT INTO ledger VALUES(1,'r','receive','A',10,0,0,100)")
	check(err)
	query, err := os.ReadFile("../src/audit.sql")
	check(err)
	rows, err := db.Query(string(query))
	check(err)
	defer rows.Close()
	result := "balanced"
	for rows.Next() {
		check(rows.Scan(&result))
	}
	check(rows.Err())
	fmt.Println(result)
}
