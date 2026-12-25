package main

import (
	"database/sql"
	"fmt"
	"os"
	"strconv"

	"github.com/mattn/go-sqlite3"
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
	_, err = db.Exec("INSERT INTO stock VALUES('A',?,2,1)", n)
	if e, ok := err.(sqlite3.Error); ok && e.ExtendedCode == sqlite3.ErrConstraintCheck {
		fmt.Println("reject")
		return
	}
	check(err)
	fmt.Println("accept")
}
