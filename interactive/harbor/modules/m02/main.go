package main

import (
	"fmt"
	"os"
	"strconv"
	"strings"
)

func main() {
	if len(os.Args) != 2 {
		panic("expected one action@time")
	}
	action, seconds, ok := strings.Cut(os.Args[1], "@")
	if !ok || (action != "confirm" && action != "expire") {
		panic("expected confirm@NNN or expire@NNN")
	}
	now, err := strconv.ParseInt(seconds, 10, 64)
	if err != nil || len(seconds) != 3 || now < 100 || now > 999 {
		panic("expected 100..999")
	}
	const expires = 160
	switch {
	case action == "confirm" && now < expires:
		fmt.Println("Confirmed")
	case action == "expire" && now >= expires:
		fmt.Println("Expired")
	default:
		fmt.Println("Conflict")
	}
}
