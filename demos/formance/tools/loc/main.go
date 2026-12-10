// funcloc FILE FUNC... : code lines (not blank, not comment-only) of the named Go functions/methods; FUNC "*" = whole file.
package main

import (
	"fmt"
	"go/ast"
	"go/parser"
	"go/token"
	"os"
	"strings"
)

func main() {
	file := os.Args[1]
	src, err := os.ReadFile(file)
	if err != nil {
		panic(err)
	}
	fs := token.NewFileSet()
	f, err := parser.ParseFile(fs, file, src, parser.ParseComments)
	if err != nil {
		panic(err)
	}
	comment := map[int]bool{}
	for _, cg := range f.Comments {
		for _, c := range cg.List {
			for l := fs.Position(c.Pos()).Line; l <= fs.Position(c.End()).Line; l++ {
				comment[l] = true
			}
		}
	}
	lines := strings.Split(string(src), "\n")
	code := func(from, to int) int {
		n := 0
		for l := from; l <= to; l++ {
			t := strings.TrimSpace(lines[l-1])
			if t == "" || (comment[l] && (strings.HasPrefix(t, "//") || strings.HasPrefix(t, "/*") || strings.HasPrefix(t, "*"))) {
				continue
			}
			n++
		}
		return n
	}
	want := map[string]bool{}
	for _, a := range os.Args[2:] {
		want[a] = true
	}
	if want["*"] {
		fmt.Printf("%s\t*\t%d\n", file, code(1, len(lines)))
		return
	}
	total := 0
	for _, d := range f.Decls {
		if fd, ok := d.(*ast.FuncDecl); ok && want[fd.Name.Name] {
			n := code(fs.Position(fd.Pos()).Line, fs.Position(fd.End()).Line)
			fmt.Printf("%s\t%s\t%d\n", file, fd.Name.Name, n)
			total += n
			delete(want, fd.Name.Name)
		}
	}
	for w := range want {
		fmt.Printf("MISSING %s\n", w)
	}
	fmt.Printf("TOTAL\t%d\n", total)
}
