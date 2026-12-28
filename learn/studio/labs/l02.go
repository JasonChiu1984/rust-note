package main

import (
	"bufio"
	"fmt"
	"math"
	"os"
	"strconv"
	"strings"
	"time"
)

func main() {
	s := bufio.NewScanner(os.Stdin)
	p := []float64{}
	last := ""
	for s.Scan() {
		f := strings.Fields(s.Text())
		if len(f) != 2 {
			panic("columns")
		}
		day, err := time.Parse("2006-01-02", f[0])
		if err != nil || day.Year() < 1 {
			panic("date or price")
		}
		v, e := strconv.ParseFloat(f[1], 64)
		if e != nil || math.IsNaN(v) || math.IsInf(v, 0) || v <= 0 || f[0] <= last {
			panic("date or price")
		}
		last = f[0]
		p = append(p, v)
	}
	if s.Err() != nil {
		panic(s.Err())
	}
	if len(p) < 3 {
		panic("need 3 closes")
	}
	a := p[len(p)-3:]
	fmt.Printf("%s  Δ %.2f%%  MA3 %.2f\n", last, 100*(a[2]/a[1]-1), (a[0]+a[1]+a[2])/3)
}
