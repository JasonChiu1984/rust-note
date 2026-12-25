package main

import (
	"fmt"
	"os"
	"strconv"
	"strings"
)

func parse(text string) string {
	args := strings.Split(text, ",")
	command := args[0]
	switch command {
	case "snapshot", "committed":
		if len(args) < 2 {
			return "usage"
		}
		seq, err := strconv.ParseInt(args[1], 10, 64)
		if err != nil {
			return "sequence"
		}
		if len(args) != 2 {
			return "usage"
		}
		return fmt.Sprintf("%s %d", command, seq)
	case "audit", "sweep", "upgrade":
		if len(args) == 1 {
			return command
		}
	}
	return "usage"
}

func main() {
	if len(os.Args) != 2 {
		panic("expected one command")
	}
	if _, err := fmt.Println(parse(os.Args[1])); err != nil {
		panic(err)
	}
}
