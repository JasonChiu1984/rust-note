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
	lo, hi, rain := math.Inf(1), math.Inf(-1), 0.0
	n := 0
	var last time.Time
	for s.Scan() {
		f := strings.Fields(s.Text())
		if len(f) != 3 {
			panic("columns")
		}
		t, e := strconv.ParseFloat(f[1], 64)
		mm, e2 := strconv.ParseFloat(f[2], 64)
		layout := "2006-01-02T15:04"
		if len(f[0]) == 5 {
			layout = "15:04"
		}
		point, err := time.Parse(layout, f[0])
		if err != nil || point.Format(layout) != f[0] || point.Minute() != 0 || n > 0 && point.Sub(last) != time.Hour {
			panic("weather row")
		}
		if e != nil || e2 != nil || mm < 0 || math.IsNaN(t) || math.IsNaN(mm) || math.IsInf(t, 0) || math.IsInf(mm, 0) {
			panic("weather row")
		}
		lo = math.Min(lo, t)
		hi = math.Max(hi, t)
		rain += mm
		last = point
		n++
	}
	if s.Err() != nil {
		panic(s.Err())
	}
	if n == 0 {
		panic("empty")
	}
	fmt.Printf("%d h  %.1f–%.1f °C  %.1f mm\n", n, lo, hi, rain)
}
