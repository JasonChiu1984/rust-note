package main

import (
	"encoding/xml"
	"fmt"
	"io"
	"net/url"
	"os"
	"strings"
)

func main() {
	d := xml.NewDecoder(os.Stdin)
	base, _ := url.Parse("https://example.org/")
	seen := map[string]bool{}
	for {
		token, err := d.Token()
		if err == io.EOF {
			break
		}
		if err != nil {
			panic(err)
		}
		tag, ok := token.(xml.StartElement)
		if !ok || tag.Name.Local != "a" {
			continue
		}
		for _, a := range tag.Attr {
			if a.Name.Local != "href" {
				continue
			}
			u, e := base.Parse(a.Value)
			if e != nil || u.Scheme != "https" || !strings.EqualFold(u.Hostname(), "example.org") || (u.Port() != "" && u.Port() != "443") || u.User != nil {
				continue
			}
			p := u.EscapedPath()
			if strings.HasPrefix(p, "/articles/") && !seen[p] {
				seen[p] = true
				fmt.Println(p)
			}
		}
	}
}
