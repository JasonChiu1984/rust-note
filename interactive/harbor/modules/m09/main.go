package main

import (
	"fmt"
	"net/http"
	"os"
	"strconv"

	"github.com/mattn/go-sqlite3"
)

func main() {
	if len(os.Args) != 2 {
		panic("expected one code")
	}
	raw, err := strconv.ParseUint(os.Args[1], 10, 16)
	if err != nil {
		panic(err)
	}
	if raw == 0 {
		panic("expected a positive code")
	}
	primary := sqlite3.ErrNo(raw & 0xff)
	status, message := http.StatusInternalServerError, "internal failure"
	if primary == sqlite3.ErrBusy || primary == sqlite3.ErrLocked {
		status, message = http.StatusServiceUnavailable, "busy"
	}
	if _, err := fmt.Println(status, message); err != nil {
		panic(err)
	}
}
