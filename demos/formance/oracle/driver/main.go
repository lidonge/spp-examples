// Oracle driver: runs the ORIGINAL numscript interpreter (internal/interpreter.RunProgram, tree-walking) on JSONL cases
// and exports the parsed AST of every send statement as a flat node table for the S++ side.
// Built with `go build -overlay` into the pinned numscript module (package internal/nsoracle), never stored in the upstream tree.
package main

import (
	"bufio"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"math/big"
	"os"
	"sort"

	"github.com/formancehq/numscript/internal/interpreter"
	"github.com/formancehq/numscript/internal/parser"
)

type BalIn struct {
	Account string `json:"account"`
	Asset   string `json:"asset"`
	Amount  string `json:"amount"`
}
type Case struct {
	ID       string  `json:"id"`
	Script   string  `json:"script"`
	Balances []BalIn `json:"balances"`
}
type Node map[string]any

type flat struct {
	nodes []Node
	next  int
	stmt  int
	accts map[string]bool
	err   string
}

func (f *flat) add(n Node) int {
	f.next++
	n["id"] = f.next
	n["stmt"] = f.stmt
	f.nodes = append(f.nodes, n)
	return f.next
}

func accountName(e parser.ValueExpr) string {
	a, ok := e.(*parser.AccountInterpLiteral)
	if !ok {
		return "?"
	}
	return a.String()
}

func numberOf(e parser.ValueExpr) string {
	switch v := e.(type) {
	case *parser.NumberLiteral:
		return v.Number.String()
	}
	return "?"
}

func monetaryAmount(e parser.ValueExpr) string {
	if m, ok := e.(*parser.MonetaryLiteral); ok {
		return numberOf(m.Amount)
	}
	return "?"
}

func portion(n Node, a parser.AllotmentValue) {
	switch v := a.(type) {
	case *parser.RemainingAllotment:
		n["isRemaining"] = true
		n["pnum"], n["pden"] = "0", "1"
	case *parser.ValueExprAllotment:
		n["isRemaining"] = false
		switch p := v.Value.(type) {
		case *parser.PercentageLiteral:
			r := p.ToRatio()
			n["pnum"], n["pden"] = r.Num().String(), r.Denom().String()
		case *parser.BinaryInfix:
			n["pnum"], n["pden"] = numberOf(p.Left), numberOf(p.Right)
		default:
			n["pnum"], n["pden"] = "?", "?"
		}
	}
}

func (f *flat) source(s parser.Source, parent, rank int, decorate func(Node)) int {
	n := Node{"parent": parent, "rank": rank, "side": "SRC", "account": "", "od": "NONE", "limit": "0", "cap": "0", "pnum": "0", "pden": "1", "isRemaining": false, "childCount": 0}
	if decorate != nil {
		decorate(n)
	}
	switch v := s.(type) {
	case *parser.SourceAccount:
		n["kind"] = "SRC_ACCOUNT"
		n["account"] = accountName(v.ValueExpr)
		f.accts[n["account"].(string)] = true
		id := f.add(n)
		return id
	case *parser.SourceOverdraft:
		n["kind"] = "SRC_ACCOUNT"
		n["account"] = accountName(v.Address)
		f.accts[n["account"].(string)] = true
		if v.Bounded == nil {
			n["od"] = "UNBOUNDED"
		} else {
			n["od"] = "UPTO"
			n["limit"] = monetaryAmount(*v.Bounded)
		}
		return f.add(n)
	case *parser.SourceInorder:
		n["kind"] = "SRC_INORDER"
		n["childCount"] = len(v.Sources)
		id := f.add(n)
		for i, c := range v.Sources {
			f.source(c, id, i, nil)
		}
		return id
	case *parser.SourceAllotment:
		n["kind"] = "SRC_ALLOT"
		n["childCount"] = len(v.Items)
		id := f.add(n)
		for i, it := range v.Items {
			it := it
			f.source(it.From, id, i, func(c Node) { portion(c, it.Allotment) })
		}
		return id
	case *parser.SourceCapped:
		n["kind"] = "SRC_CAPPED"
		n["cap"] = monetaryAmount(v.Cap)
		n["childCount"] = 1
		id := f.add(n)
		f.source(v.From, id, 0, nil)
		return id
	}
	f.err = fmt.Sprintf("unsupported source %T", s)
	n["kind"] = "SRC_ACCOUNT"
	return f.add(n)
}

func (f *flat) keptOrDest(k parser.KeptOrDestination, parent, rank int, decorate func(Node)) int {
	switch v := k.(type) {
	case *parser.DestinationKept:
		n := Node{"parent": parent, "rank": rank, "side": "DST", "kind": "DST_KEPT", "account": "", "od": "NONE", "limit": "0", "cap": "0", "pnum": "0", "pden": "1", "isRemaining": false, "childCount": 0}
		if decorate != nil {
			decorate(n)
		}
		return f.add(n)
	case *parser.DestinationTo:
		return f.dest(v.Destination, parent, rank, decorate)
	}
	f.err = "unsupported kept/dest"
	return 0
}

func (f *flat) dest(d parser.Destination, parent, rank int, decorate func(Node)) int {
	n := Node{"parent": parent, "rank": rank, "side": "DST", "account": "", "od": "NONE", "limit": "0", "cap": "0", "pnum": "0", "pden": "1", "isRemaining": false, "childCount": 0}
	if decorate != nil {
		decorate(n)
	}
	switch v := d.(type) {
	case *parser.DestinationAccount:
		n["kind"] = "DST_ACCOUNT"
		n["account"] = accountName(v.ValueExpr)
		f.accts[n["account"].(string)] = true
		return f.add(n)
	case *parser.DestinationAllotment:
		n["kind"] = "DST_ALLOT"
		n["childCount"] = len(v.Items)
		id := f.add(n)
		for i, it := range v.Items {
			it := it
			f.keptOrDest(it.To, id, i, func(c Node) { portion(c, it.Allotment) })
		}
		return id
	case *parser.DestinationInorder:
		n["kind"] = "DST_INORDER"
		n["childCount"] = len(v.Clauses) + 1
		id := f.add(n)
		for i, cl := range v.Clauses {
			cl := cl
			f.keptOrDest(cl.To, id, i, func(c Node) { c["cap"] = monetaryAmount(cl.Cap); c["isClause"] = true })
		}
		f.keptOrDest(v.Remaining, id, len(v.Clauses), func(c Node) { c["isClause"] = false })
		return id
	}
	f.err = fmt.Sprintf("unsupported destination %T", d)
	n["kind"] = "DST_KEPT"
	return f.add(n)
}

func exportAST(p parser.Program) (map[string]any, string) {
	f := &flat{accts: map[string]bool{}}
	var sends []map[string]any
	for si, st := range p.Statements {
		f.stmt, f.next = si+1, 0
		s, ok := st.(*parser.SendStatement)
		if !ok {
			return nil, "non-send statement"
		}
		lit, ok := s.SentValue.(*parser.SentValueLiteral)
		if !ok {
			return nil, "send-all"
		}
		mon := lit.Monetary.(*parser.MonetaryLiteral)
		asset := mon.Asset.(*parser.AssetLiteral).Asset
		sr := f.source(s.Source, 0, 0, nil)
		dr := f.dest(s.Destination, 0, 0, nil)
		sends = append(sends, map[string]any{"asset": asset, "amount": numberOf(mon.Amount), "srcRoot": sr, "dstRoot": dr, "firstNode": 0})
	}
	// nodes carry ids unique over the whole program; statement index is derived from the roots' order
	for i := range f.nodes {
		_ = i
	}
	var accts []string
	for a := range f.accts {
		accts = append(accts, a)
	}
	sort.Strings(accts)
	return map[string]any{"sends": sends, "nodes": f.nodes, "accounts": accts}, f.err
}

func classify(e interpreter.InterpreterError) map[string]any {
	var mf interpreter.MissingFundsErr
	var as interpreter.InvalidAllotmentSum
	var ra interpreter.InvalidRemainingAllotment
	var np interpreter.NegativePortion
	var na interpreter.NegativeAmountErr
	switch {
	case errors.As(e, &mf):
		return map[string]any{"kind": "MISSING_FUNDS", "needed": mf.Needed.String(), "available": mf.Available.String()}
	case errors.As(e, &as):
		return map[string]any{"kind": "INVALID_ALLOTMENT_SUM"}
	case errors.As(e, &ra):
		return map[string]any{"kind": "INVALID_REMAINING"}
	case errors.As(e, &np):
		return map[string]any{"kind": "NEGATIVE_PORTION"}
	case errors.As(e, &na):
		return map[string]any{"kind": "NEGATIVE_AMOUNT"}
	}
	return map[string]any{"kind": "OTHER", "text": e.Error()}
}

func main() {
	in, _ := os.Open(os.Args[1])
	out, _ := os.Create(os.Args[2])
	defer out.Close()
	w := bufio.NewWriterSize(out, 1<<20)
	defer w.Flush()
	sc := bufio.NewScanner(in)
	sc.Buffer(make([]byte, 1<<20), 1<<26)
	for sc.Scan() {
		var c Case
		if err := json.Unmarshal(sc.Bytes(), &c); err != nil {
			panic(err)
		}
		res := map[string]any{"id": c.ID}
		pr := parser.Parse(c.Script)
		if len(pr.Errors) != 0 {
			res["error"] = map[string]any{"kind": "PARSE", "text": pr.Errors[0].Error()}
			b, _ := json.Marshal(res)
			w.Write(b)
			w.WriteString("\n")
			continue
		}
		ast, unsup := exportAST(pr.Value)
		if unsup != "" {
			res["error"] = map[string]any{"kind": "UNSUPPORTED", "text": unsup}
			b, _ := json.Marshal(res)
			w.Write(b)
			w.WriteString("\n")
			continue
		}
		res["ast"] = ast
		var rows interpreter.Balances
		bal := map[[2]string]*big.Int{}
		for _, b := range c.Balances {
			n, _ := new(big.Int).SetString(b.Amount, 10)
			rows = append(rows, interpreter.BalanceRow{Account: b.Account, Asset: b.Asset, Amount: new(big.Int).Set(n)})
			bal[[2]string{b.Account, b.Asset}] = new(big.Int).Set(n)
		}
		store := interpreter.StaticStore{Balances: rows}
		r, ierr := interpreter.RunProgram(context.Background(), pr.Value, map[string]string{}, store, map[string]struct{}{})
		if ierr != nil {
			res["error"] = classify(ierr)
		} else {
			var ps []map[string]any
			for _, p := range r.Postings {
				ps = append(ps, map[string]any{"source": p.Source, "destination": p.Destination, "amount": p.Amount.String(), "asset": p.Asset})
				k1, k2 := [2]string{p.Source, p.Asset}, [2]string{p.Destination, p.Asset}
				if bal[k1] == nil {
					bal[k1] = new(big.Int)
				}
				if bal[k2] == nil {
					bal[k2] = new(big.Int)
				}
				bal[k1].Sub(bal[k1], p.Amount)
				bal[k2].Add(bal[k2], p.Amount)
			}
			res["postings"] = ps
			var bs []map[string]any
			keys := make([][2]string, 0, len(bal))
			for k := range bal {
				keys = append(keys, k)
			}
			sort.Slice(keys, func(i, j int) bool {
				if keys[i][0] != keys[j][0] {
					return keys[i][0] < keys[j][0]
				}
				return keys[i][1] < keys[j][1]
			})
			for _, k := range keys {
				bs = append(bs, map[string]any{"account": k[0], "asset": k[1], "amount": bal[k].String()})
			}
			res["balances"] = bs
		}
		b, _ := json.Marshal(res)
		w.Write(b)
		w.WriteString("\n")
	}
}
