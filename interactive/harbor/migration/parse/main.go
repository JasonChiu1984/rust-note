package main

import (
	"bufio"
	"errors"
	"fmt"
	"os"
	"regexp"
	"strconv"
	"strings"
)

type Line struct {
	SKU string
	Qty int
}

var skuPattern = regexp.MustCompile(`^[A-Za-z0-9_-]{1,48}$`)
var amount = regexp.MustCompile(`^[1-9][0-9]{0,6}$`)

func parse(row string) (Line, error) {
	sku, digits, ok := strings.Cut(row, ",")
	if !ok || strings.Contains(digits, ",") {
		return Line{}, errors.New("shape")
	}
	if !skuPattern.MatchString(sku) {
		return Line{}, errors.New("sku")
	}
	if !amount.MatchString(digits) {
		return Line{}, errors.New("qty")
	}
	qty, err := strconv.Atoi(digits)
	if err != nil || qty > 1_000_000 {
		return Line{}, errors.New("qty")
	}
	return Line{sku, qty}, nil
}
func main() {
	input := bufio.NewScanner(os.Stdin)
	for input.Scan() {
		item, err := parse(input.Text())
		if err != nil {
			fmt.Println("ERR", err)
			continue
		}
		fmt.Println("OK", item.SKU, item.Qty)
	}
	if err := input.Err(); err != nil {
		panic(err)
	}
}
